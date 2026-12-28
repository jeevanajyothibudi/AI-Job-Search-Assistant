from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.core.resume_parser import extract_skills, extract_text_from_pdf
from app.models.resume import Resume
from app.models.profile import ApplicationProfile
from app.models.user import User
from app.schemas.resume import ResumeResponse

router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def to_response(resume: Resume) -> ResumeResponse:
    return ResumeResponse(
        id=resume.id,
        filename=resume.filename,
        skills=[s for s in resume.skills.split(",") if s],
        uploaded_at=resume.uploaded_at,
    )


@router.post("/upload", response_model=ResumeResponse)
def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    pdf_bytes = file.file.read(MAX_FILE_SIZE + 1)

    if len(pdf_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large (max 5 MB)")

    if not pdf_bytes.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="File is not a valid PDF")

    try:
        text = extract_text_from_pdf(pdf_bytes)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read the PDF")

    if not text:
        raise HTTPException(
            status_code=422,
            detail="No text found in the PDF (scanned resumes are not supported yet)"
        )

    skills = ",".join(extract_skills(text))

    resume = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).first()

    if resume:
        resume.filename = file.filename
        resume.extracted_text = text
        resume.skills = skills
    else:
        resume = Resume(
            user_id=current_user.id,
            filename=file.filename,
            extracted_text=text,
            skills=skills,
        )
        db.add(resume)

    profile = db.get(ApplicationProfile, current_user.id)
    if profile is None:
        profile = ApplicationProfile(user_id=current_user.id)
        db.add(profile)
    profile.pdf = pdf_bytes

    db.commit()
    db.refresh(resume)

    return to_response(resume)


@router.get("/me", response_model=ResumeResponse)
def get_my_resume(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    resume = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(status_code=404, detail="No resume uploaded yet")

    return to_response(resume)
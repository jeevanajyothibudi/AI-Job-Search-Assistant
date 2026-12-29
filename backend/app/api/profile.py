from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.profile import ApplicationProfile
from app.models.resume import Resume
from app.models.user import User

router = APIRouter(prefix="/profile", tags=["Application profile"])


class Details(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(default="", max_length=100)
    email: EmailStr
    phone: str = Field(default="", max_length=32)
    city: str = Field(default="", max_length=150)
    phone_country: Literal["", "India"] = ""
    experience_years: str = Field(default="", pattern=r"^(?:[0-9]{1,2}(?:[.][0-9]{1,2})?)?$")
    notice_days: str = Field(default="", pattern=r"^[0-9]{0,3}$")
    expected_salary: str = Field(default="", max_length=80)
    relocate: Literal["", "Yes", "No"] = ""
    india_authorized: Literal["", "Yes", "No"] = ""
    india_sponsorship: Literal["", "Yes", "No"] = ""
    us_authorized: Literal["", "Yes", "No"] = ""
    us_sponsorship: Literal["", "Yes", "No"] = ""
    school: str = Field(default="", max_length=200)
    degree: str = Field(default="", max_length=120)
    discipline: str = Field(default="", max_length=120)
    linkedin: HttpUrl | None = None
    github: HttpUrl | None = None
    website: HttpUrl | None = None
    skills: str = Field(default="", max_length=1500)


@router.get("")
def read_profile(response: Response, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    response.headers["Cache-Control"] = "no-store"
    profile = db.get(ApplicationProfile, user.id)
    resume = db.query(Resume).filter_by(user_id=user.id).first()
    first, _, last = user.full_name.strip().partition(" ")
    details = profile.details if profile and profile.details else {
        "first_name": first, "last_name": last, "email": user.email,
        "skills": resume.skills if resume else "",
    }
    return {
        "details": details,
        "saved": bool(profile and profile.details),
        "filename": resume.filename if resume else None,
        "has_pdf": db.query(ApplicationProfile.user_id).filter(
            ApplicationProfile.user_id == user.id,
            ApplicationProfile.pdf.isnot(None)
        ).first() is not None,
    }


@router.put("", status_code=204)
def save_profile(details: Details, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    profile = db.get(ApplicationProfile, user.id)
    if profile is None:
        profile = ApplicationProfile(user_id=user.id)
        db.add(profile)
    profile.details = details.model_dump(mode="json")
    db.commit()


@router.get("/resume")
def download_resume(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = db.get(ApplicationProfile, user.id)
    if not profile or not profile.pdf:
        raise HTTPException(404, "Upload your PDF again to enable attachments")
    return Response(profile.pdf, media_type="application/pdf", headers={
        "Cache-Control": "no-store", "Content-Disposition": 'attachment; filename="resume.pdf"'
    })

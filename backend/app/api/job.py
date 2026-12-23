from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.job import JobApplication
from app.schemas.job import JobCreate, JobResponse, JobUpdate
from app.models.resume import Resume
from app.core.matcher import calculate_match
from app.schemas.resume import MatchResponse
from app.services.reward_service import award_reward
from datetime import date
from sqlalchemy.exc import IntegrityError


router = APIRouter(
    prefix="/jobs",
    tags=["Job Applications"]
)


# CREATE JOB

@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED
)
def create_job(
    job: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    def find_existing_job():
        return db.query(JobApplication).filter(
            JobApplication.user_id == current_user.id,
            JobApplication.source == job.source,
            JobApplication.external_id == job.external_id
        ).with_for_update().first()

    def handle_existing_job(existing_job):
        if (
            job.status == "Applied"
            and existing_job.status == "Saved"
        ):
            existing_job.status = "Applied"

            existing_job.application_date = (
                job.application_date or date.today()
            )

            award_reward(
                db=db,
                user_id=current_user.id,
                job_id=existing_job.id,
                action="Applied"
            )

        db.commit()
        db.refresh(existing_job)

        return existing_job

    # Check whether external job already exists
    if job.source and job.external_id:
        existing_job = find_existing_job()

        if existing_job:
            return handle_existing_job(existing_job)

    # Create a new job application
    job_data = job.model_dump()

    if (
        job.status == "Applied"
        and not job_data["application_date"]
    ):
        job_data["application_date"] = date.today()

    new_job = JobApplication(
        **job_data,
        user_id=current_user.id
    )

    try:
        db.add(new_job)
        db.flush()

        award_reward(
            db=db,
            user_id=current_user.id,
            job_id=new_job.id,
            action="Saved"
        )

        if new_job.status != "Saved":
            award_reward(
                db=db,
                user_id=current_user.id,
                job_id=new_job.id,
                action=new_job.status
            )

        db.commit()
        db.refresh(new_job)

        return new_job

    except IntegrityError:
        db.rollback()

        # Handle simultaneous duplicate requests
        if job.source and job.external_id:
            existing_job = find_existing_job()

            if existing_job:
                return handle_existing_job(existing_job)

        raise


# GET ALL JOBS

@router.get("/", response_model=list[JobResponse])
def get_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    jobs = db.query(JobApplication).filter(
        JobApplication.user_id == current_user.id
    ).all()

    return jobs


# RESUME MATCHING

@router.get("/{job_id}/match", response_model=MatchResponse)
def match_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = db.query(JobApplication).filter(
        JobApplication.id == job_id,
        JobApplication.user_id == current_user.id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    if not job.job_description:
        raise HTTPException(
            status_code=422,
            detail="This job has no description to match against"
        )

    resume = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Upload a resume first"
        )

    resume_skills = [
        s for s in resume.skills.split(",") if s
    ]

    result = calculate_match(
        job.job_description,
        resume_skills
    )

    return MatchResponse(
        job_id=job.id,
        match_score=result["match_score"],
        matched_skills=result["matched_skills"],
        missing_skills=result["missing_skills"],
    )


# GET SINGLE JOB

@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = db.query(JobApplication).filter(
        JobApplication.id == job_id,
        JobApplication.user_id == current_user.id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    return job


# UPDATE JOB

@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_update: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = db.query(JobApplication).filter(
        JobApplication.id == job_id,
        JobApplication.user_id == current_user.id
    ).with_for_update().first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    update_data = job_update.model_dump(
        exclude_unset=True
    )

    for field in ["company_name", "job_title", "status"]:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

    old_status = job.status

    for key, value in update_data.items():
        setattr(job, key, value)

    # Award EXP only when application status changes
    if "status" in update_data and job.status != old_status:
        award_reward(
            db=db,
            user_id=current_user.id,
            job_id=job.id,
            action=job.status
        )

    db.commit()
    db.refresh(job)

    return job


# DELETE JOB

@router.delete(
    "/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = db.query(JobApplication).filter(
        JobApplication.id == job_id,
        JobApplication.user_id == current_user.id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    db.delete(job)
    db.commit()
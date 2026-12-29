
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.resume import Resume
from app.core.matcher import calculate_match
from app.services.job_boards import fetch_jobs
from app.services.job_filter import filter_jobs,filter_by_freshness
from app.core.config import settings
from app.services.mock_job_service import fetch_mock_jobs


router = APIRouter(
    prefix="/discover",
    tags=["Job Discovery"]
)


@router.get("/jobs")
async def discover_jobs(
    title: str = Query(..., min_length=2, max_length=100),
    location: str = Query("", max_length=100),
    limit: int = Query(10, ge=1, le=50),
    freshness: Literal["all", "1h", "24h", "7d"] = "all",
    experience_level: Literal[
        "all",
        "entry_level",
        "one_year_required",
        "experienced",
        "unknown"
    ] = "all",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        if settings.MOCK_JOBS_ENABLED:
            jobs = await fetch_mock_jobs(
                title=title.strip(),
                location=location.strip(),
                results_per_page=limit
            )
        else:
            jobs = await fetch_jobs(
                title=title.strip(),
                location=location.strip()
            )

        filtered_jobs = filter_jobs(
            jobs,
            experience_level
        )
        filtered_jobs = filter_by_freshness(filtered_jobs, freshness)[:limit]

    except RuntimeError as error:
        print(f"[JOB DISCOVERY ERROR] {error}")

        raise HTTPException(
            status_code=502,
            detail="Unable to fetch jobs."
        ) from None

    # Fetch only the logged-in user's resume
    resume = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).first()

    resume_skills = []

    if resume and resume.skills:
        resume_skills = [
            skill.strip()
            for skill in resume.skills.split(",")
            if skill.strip()
        ]

    # Calculate skill compatibility
    for job in filtered_jobs:

        match_description = job.pop("_match_description", None) or job.get("job_description") or ""
        job["match_score"] = None
        job["matched_skills"] = []
        job["missing_skills"] = []
        job["job_skills"] = []

        if resume_skills:
            result = calculate_match(
                match_description,
                resume_skills
            )

            job["job_skills"] = result["job_skills"]
            job["matched_skills"] = result["matched_skills"]
            job["missing_skills"] = result["missing_skills"]

            if result["job_skills"]:
                job["match_score"] = result["match_score"]

    return {
        "mock_mode": settings.MOCK_JOBS_ENABLED,
        "freshness": freshness,
        "total_fetched": len(jobs),
        "count": len(filtered_jobs),
        "experience_level": experience_level,
        "has_resume": resume is not None,
        "has_resume_skills": bool(resume_skills),
        "jobs": filtered_jobs
    }

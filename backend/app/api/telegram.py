
import secrets
import hashlib
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.resume import Resume
from app.core.matcher import calculate_match
from app.services.mock_job_service import fetch_mock_jobs
from app.services.telegram_service import send_telegram_message
from app.services.notification_history import (
    get_new_jobs,
    save_sent_jobs
)

router = APIRouter(
    prefix="/telegram",
    tags=["Telegram"]
)


@router.post("/link")
def generate_link_code(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.telegram_chat_id is not None:
        raise HTTPException(
            status_code=409,
            detail="Telegram account already connected"
        )

    code = secrets.token_urlsafe(32)

    current_user.telegram_link_code = hashlib.sha256(
        code.encode()
    ).hexdigest()

    current_user.telegram_link_expires_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    )

    db.commit()

    return {
        "link_code": code,
        "expires_in_minutes": 10
    }


@router.get("/status")
def telegram_status(
    current_user: User = Depends(get_current_user)
):
    return {
        "connected": current_user.telegram_chat_id is not None,
        "enabled": current_user.telegram_enabled
    }


@router.post("/disconnect")
def disconnect_telegram(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    current_user.telegram_chat_id = None
    current_user.telegram_enabled = False
    current_user.telegram_link_code = None
    current_user.telegram_link_expires_at = None

    db.commit()

    return {
        "message": "Telegram disconnected successfully"
    }


class JobPreferences(BaseModel):
    job_title: str = Field(min_length=2, max_length=150)
    location: str = Field(default="", max_length=150)


@router.post("/preferences")
def save_preferences(
    preferences: JobPreferences,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    title = preferences.job_title.strip()

    if len(title) < 2:
        raise HTTPException(
            status_code=422,
            detail="Enter a valid job title"
        )

    current_user.preferred_job_title = title
    current_user.preferred_job_location = (
        preferences.location.strip()
    )

    db.commit()

    return {
        "message": "Job preferences saved successfully",
        "job_title": current_user.preferred_job_title,
        "location": current_user.preferred_job_location
    }


@router.get("/preferences")
def get_preferences(
    current_user: User = Depends(get_current_user)
):
    return {
        "job_title": current_user.preferred_job_title,
        "location": current_user.preferred_job_location
    }


@router.post("/test-notification")
async def test_job_notification(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if (
        not current_user.telegram_chat_id
        or not current_user.telegram_enabled
    ):
        raise HTTPException(
            status_code=400,
            detail="Connect Telegram first"
        )

    if not current_user.preferred_job_title:
        raise HTTPException(
            status_code=400,
            detail="Save job preferences first"
        )

    jobs = await fetch_mock_jobs(
        title=current_user.preferred_job_title,
        location=current_user.preferred_job_location or "",
        results_per_page=5
    )

    # Filter previously notified jobs
    jobs = get_new_jobs(db, current_user.id, jobs)

    if not jobs:
        return {
            "message": "No new jobs to notify",
            "jobs_count": 0,
            "matched_count": 0,
            "mock_mode": True
        }

    # Fetch user's latest resume
    resume = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).order_by(Resume.id.desc()).first()

    resume_skills = []

    if resume and resume.skills:
        resume_skills = [
            skill.strip()
            for skill in resume.skills.split(",")
            if skill.strip()
        ]

    # Calculate resume match scores
    for job in jobs:
        job["match_score"] = None

        if resume_skills:
            result = calculate_match(
                job.get("job_description") or "",
                resume_skills
            )

            if result["job_skills"]:
                job["match_score"] = result["match_score"]

    # Sort jobs by match score
    jobs.sort(
        key=lambda job: (
            job["match_score"]
            if job["match_score"] is not None
            else -1
        ),
        reverse=True
    )

    matched_count = sum(
        1 for job in jobs
        if job["match_score"] is not None
        and job["match_score"] >= 60
    )

    # Build Telegram message
    lines = [
        "🚀 AI Job Assistant",
        "",
        "🧪 TEST MODE - Demo jobs only",
        "",
        f"Hello {current_user.full_name}!",
        f"🔍 Role: {current_user.preferred_job_title}",
        f"📍 Location: {current_user.preferred_job_location or 'Any'}",
        f"📢 Demo jobs found: {len(jobs)}",
        f"🎯 Jobs with 60%+ match: {matched_count}",
        ""
    ]

    for index, job in enumerate(jobs, start=1):
        score = job["match_score"]

        match_text = (
            f"{score}%"
            if score is not None
            else "Not available"
        )

        lines.extend([
            f"{index}. {job['job_title']}",
            f"🏢 {job['company_name']}",
            f"📍 {job['location']}",
            f"🎯 Resume match: {match_text}",
            ""
        ])

    if not resume_skills:
        lines.append(
            "Upload your resume to receive match scores."
        )

    lines.append("Open AI Job Assistant to explore jobs.")

    # Send Telegram notification
    sent = await send_telegram_message(
        current_user.telegram_chat_id,
        "\n".join(lines)
    )

    if not sent:
        raise HTTPException(
            status_code=502,
            detail="Telegram notification failed"
        )

    # Save history only after successful delivery
    save_sent_jobs(db, current_user.id, jobs)

    return {
        "message": "Test notification sent successfully",
        "jobs_count": len(jobs),
        "matched_count": matched_count,
        "mock_mode": True
    }

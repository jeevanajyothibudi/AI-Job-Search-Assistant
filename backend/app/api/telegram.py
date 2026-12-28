
import secrets
import hashlib
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.services.job_notification_service import notify_user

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

    try:
        result = await notify_user(db, current_user)
    except RuntimeError:
        raise HTTPException(status_code=502, detail="Greenhouse unavailable") from None
    if result["status"] == "failed":
        raise HTTPException(status_code=502, detail="Telegram delivery failed")
    return {
        **result,
        "message": "Digest sent" if result["status"] == "sent" else "No new jobs in the last hour",
        "mock_mode": False,
    }

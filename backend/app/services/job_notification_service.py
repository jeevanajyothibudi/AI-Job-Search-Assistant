
import logging

from sqlalchemy.orm import Session

from app.models.user import User
from app.services.adzuna_service import fetch_jobs
from app.services.job_filter import filter_by_freshness
from app.services.telegram_service import send_telegram_message
from app.services.notification_history import (
    get_new_jobs,
    save_sent_jobs
)

logger = logging.getLogger(__name__)

DASHBOARD_URL = (
    "https://ai-job-search-assistant-topaz.vercel.app/dashboard"
)


async def notify_user(db: Session, user: User):

    # Verify Telegram connection and preferences
    if (
        not user.telegram_enabled
        or not user.telegram_chat_id
        or not user.preferred_job_title
    ):
        return {
            "status": "skipped",
            "jobs_count": 0
        }

    logger.info("Checking notifications for user %s", user.id)

    # Fetch real jobs
    jobs = await fetch_jobs(
        title=user.preferred_job_title,
        location=user.preferred_job_location or "",
        results_per_page=50
    )

    logger.info("Total jobs fetched: %s", len(jobs))

    # Temporary 24-hour filter for testing
    jobs = filter_by_freshness(jobs, "24h")

    logger.info("Jobs after freshness filter: %s", len(jobs))

    # Remove previously notified jobs
    new_jobs = get_new_jobs(db, user.id, jobs)

    logger.info("Jobs after duplicate filter: %s", len(new_jobs))

    if not new_jobs:
        logger.info("No new jobs for user %s", user.id)

        return {
            "status": "no_new_jobs",
            "jobs_count": 0
        }

    # Build Telegram message
    lines = [
        "🚀 CareerQuest Job Alert",
        "",
        f"Hello {user.full_name}!",
        "",
        f"🔍 Role: {user.preferred_job_title}",
        f"📍 Location: {user.preferred_job_location or 'Any'}",
        f"🔔 New jobs found: {len(new_jobs)}",
        "⏰ Posted within the last 24 hours",
        ""
    ]

    # Preview the first five jobs
    for index, job in enumerate(new_jobs[:5], start=1):
        lines.extend([
            f"{index}. {job.get('job_title') or 'Unknown role'}",
            f"🏢 {job.get('company_name') or 'Unknown company'}",
            ""
        ])

    lines.extend([
        "Explore the latest opportunities:",
        DASHBOARD_URL
    ])

    # Send Telegram notification
    logger.info("Sending Telegram notification to user %s", user.id)

    sent = await send_telegram_message(
        user.telegram_chat_id,
        "\n".join(lines)
    )

    if not sent:
        logger.warning(
            "Telegram notification failed for user %s",
            user.id
        )

        return {
            "status": "failed",
            "jobs_count": 0
        }

    # Save history only after successful delivery
    save_sent_jobs(db, user.id, new_jobs)

    logger.info(
        "Successfully notified user %s about %s jobs",
        user.id,
        len(new_jobs)
    )

    return {
        "status": "sent",
        "jobs_count": len(new_jobs)
    }

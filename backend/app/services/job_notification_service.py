
import logging

from sqlalchemy.orm import Session

from app.models.user import User
from app.models.resume import Resume
from app.core.matcher import calculate_match
from app.services.job_boards import fetch_jobs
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
        include_remote=False  # Remote feed data is delayed or only last-updated.
    )

    logger.info("Total jobs fetched: %s", len(jobs))

    jobs = filter_by_freshness(jobs, "1h")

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

    resume = db.query(Resume).filter(Resume.user_id == user.id).first()
    skills = [s.strip() for s in resume.skills.split(",") if s.strip()] if resume else []
    for job in new_jobs:
        result = calculate_match(job.get("job_description", ""), skills)
        job["match_score"] = result["match_score"] if skills and result["job_skills"] else None
    new_jobs.sort(key=lambda job: job["match_score"] or 0, reverse=True)
    matched = sum((job["match_score"] or 0) >= 60 for job in new_jobs)

    # Build Telegram message
    lines = [
        "🚀 CareerQuest Job Alert",
        "",
        f"Hello {user.full_name}!",
        "",
        f"🔍 Role: {user.preferred_job_title}",
        f"📍 Location: {user.preferred_job_location or 'Any'}",
        f"🔔 New jobs found: {len(new_jobs)}",
        f"🎯 Resume matches (60%+): {matched}" if skills else "Resume matches unavailable. Upload a resume with skills.",
        "⏰ Published within the last hour (Ashby may include republished jobs)",
        ""
    ]

    # Preview the first five jobs
    for index, job in enumerate(new_jobs[:5], start=1):
        lines.extend([
            f"{index}. {job.get('job_title') or 'Unknown role'}"[:140],
            f"🏢 {job.get('company_name') or 'Unknown company'}"[:100],
            f"Match: {job['match_score']}%" if job["match_score"] is not None else "Match unavailable",
            job.get("job_url", "") if len(job.get("job_url", "")) < 300 else "",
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
        "matched_count": matched,
        "jobs_count": len(new_jobs)
    }


import asyncio
import logging

from sqlalchemy import text

from app.core.database import SessionLocal, engine
from app.models.user import User
from app.services.job_notification_service import notify_user

logger = logging.getLogger(__name__)


async def _run_notification_cycle():

    summary = {
        "total_users": 0,
        "sent": 0,
        "no_new_jobs": 0,
        "skipped": 0,
        "failed": 0,
        "jobs_notified": 0
    }

    # Find eligible users
    with SessionLocal() as db:
        user_ids = [
            row[0]
            for row in db.query(User.id).filter(
                User.telegram_enabled.is_(True),
                User.telegram_chat_id.isnot(None),
                User.preferred_job_title.isnot(None)
            ).all()
        ]

    summary["total_users"] = len(user_ids)

    logger.info(
        "Checking jobs for %s users",
        len(user_ids)
    )

    # Process users individually
    for user_id in user_ids:

        with SessionLocal() as db:

            try:
                user = db.get(User, user_id)

                if user is None:
                    summary["skipped"] += 1
                    continue

                result = await notify_user(db, user)

                status = result["status"]

                summary[status] += 1

                if status == "sent":
                    summary["jobs_notified"] += (
                        result["jobs_count"]
                    )

            except Exception as exc:
                db.rollback()

                summary["failed"] += 1

                logger.error(
                    "Notification failed for user %s: %s",
                    user_id,
                    type(exc).__name__
                )

    logger.info(
        "Notification cycle completed: %s",
        summary
    )

    return summary


async def run_notification_cycle():

    lock_id = 728451

    with engine.connect() as connection:

        acquired = connection.execute(
            text("SELECT pg_try_advisory_lock(:lock_id)"),
            {"lock_id": lock_id}
        ).scalar()

        connection.commit()

        if not acquired:
            logger.info(
                "Another notification worker is running."
            )

            return {
                "status": "already_running"
            }

        try:
            return await _run_notification_cycle()

        finally:
            connection.execute(
                text("SELECT pg_advisory_unlock(:lock_id)"),
                {"lock_id": lock_id}
            )

            connection.commit()


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    # Suppress HTTP request logs containing sensitive URLs
    logging.getLogger("httpx").setLevel(logging.CRITICAL)
    logging.getLogger("httpcore").setLevel(logging.CRITICAL)

    result = asyncio.run(run_notification_cycle())

    # Mark GitHub Actions as failed if notifications fail
    if result.get("failed", 0) > 0:
        logger.error(
            "Notification cycle finished with failures."
        )
        raise SystemExit(1)

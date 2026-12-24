
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.telegram_notification import TelegramNotification


def get_new_jobs(db: Session, user_id: int, jobs: list):
    records = db.query(
        TelegramNotification.source,
        TelegramNotification.external_job_id
    ).filter(
        TelegramNotification.user_id == user_id
    ).all()

    seen = {
        (source, external_id)
        for source, external_id in records
    }

    new_jobs = []

    for job in jobs:
        source = job.get("source")
        external_id = job.get("external_id")

        if not source or not external_id:
            continue

        key = (source, str(external_id))

        if key not in seen:
            new_jobs.append(job)
            seen.add(key)

    return new_jobs


def save_sent_jobs(db: Session, user_id: int, jobs: list):
    for job in jobs:
        statement = insert(TelegramNotification).values(
            user_id=user_id,
            source=job["source"],
            external_job_id=str(job["external_id"])
        ).on_conflict_do_nothing(
            constraint="uq_telegram_user_job"
        )

        db.execute(statement)

    db.commit()

"""Add only the profile table when the live Alembic history is ahead of this checkout."""
from sqlalchemy import inspect, text

from app.core.database import engine
from app.models.user import User
from app.models.profile import ApplicationProfile


def setup():
    with engine.begin() as conn:
        version = conn.scalar(text("SELECT version_num FROM alembic_version"))
        if version not in {"75502c9994f1", "4258844dacd9", "e3d205b124ce"}:
            raise RuntimeError("Unexpected schema revision. No changes made.")
        schema = inspect(conn)
        if not all(schema.has_table(t) for t in (User.__tablename__, "resumes", "telegram_notifications")):
            raise RuntimeError("Expected CareerQuest tables missing. No changes made.")
        ApplicationProfile.__table__.create(conn, checkfirst=True)
        columns = inspect(conn).get_columns("application_profiles")
        if {c["name"] for c in columns} != {"user_id", "details", "pdf"}:
            raise RuntimeError("Incompatible application profile schema.")
    print("Application profile storage ready. Migration history unchanged.")


if __name__ == "__main__":
    setup()


from sqlalchemy import (
    Column, Integer, String, ForeignKey,
    DateTime, UniqueConstraint, func
)

from app.core.database import Base


class TelegramNotification(Base):
    __tablename__ = "telegram_notifications"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    source = Column(String(50), nullable=False)

    external_job_id = Column(
        String(255), nullable=False
    )

    sent_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "source",
            "external_job_id",
            name="uq_telegram_user_job"
        ),
    )

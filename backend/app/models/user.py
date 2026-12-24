
from sqlalchemy import (
    Column, Integer, String, BigInteger,
    Boolean, DateTime
)
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)

    # Telegram integration
    telegram_chat_id = Column(
        BigInteger, unique=True, nullable=True
    )

    telegram_enabled = Column(
        Boolean, nullable=False, default=False,
        server_default="false"
    )

    telegram_link_code = Column(
        String(64), unique=True, nullable=True
    )

    telegram_link_expires_at = Column(
        DateTime(timezone=True), nullable=True
    )

    # Job notification preferences
    preferred_job_title = Column(
        String(150), nullable=True
    )

    preferred_job_location = Column(
        String(150), nullable=True
    )

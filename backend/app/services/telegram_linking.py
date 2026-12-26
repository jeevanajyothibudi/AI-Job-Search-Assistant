
import hashlib
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.models.user import User


def link_account(chat_id: int, code: str) -> str:
    code_hash = hashlib.sha256(
        code.encode()
    ).hexdigest()

    with SessionLocal() as db:
        existing = db.query(User).filter(
            User.telegram_chat_id == chat_id
        ).first()

        if existing:
            return (
                "Your Telegram account is already connected.\n"
                "Open AI Job Assistant to check your connection status."
            )

        user = db.query(User).filter(
            User.telegram_link_code == code_hash,
            User.telegram_link_expires_at > datetime.now(timezone.utc),
            User.telegram_chat_id.is_(None)
        ).with_for_update().first()

        if not user:
            return (
                "Invalid, expired or already used linking code.\n"
                "Please generate a new link in AI Job Assistant."
            )

        user.telegram_chat_id = chat_id
        user.telegram_enabled = True
        user.telegram_link_code = None
        user.telegram_link_expires_at = None

        try:
            db.commit()

        except IntegrityError:
            db.rollback()

            return (
                "Account linking conflict. Please check your "
                "connection status and try again."
            )

        return (
            "Account connected successfully!\n"
            "AI Job Assistant Telegram alerts are enabled."
        )

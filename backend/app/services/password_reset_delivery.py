
import logging

from app.core.database import SessionLocal
from app.models.user import User

from app.services.email_service import (
    send_password_reset_email
)

from app.services.password_reset_service import (
    hash_reset_token
)


logger = logging.getLogger(__name__)


def clear_failed_reset_token(token_hash: str) -> None:

    db = SessionLocal()

    try:
        updated = db.query(User).filter(
            User.password_reset_token_hash == token_hash
        ).update(
            {
                User.password_reset_token_hash: None,
                User.password_reset_expires_at: None
            },
            synchronize_session=False
        )

        db.commit()

        if updated:
            logger.info(
                "Failed password reset token cleared"
            )

    except Exception as error:
        db.rollback()

        logger.error(
            "Reset token cleanup failed: %s",
            type(error).__name__
        )

    finally:
        db.close()


async def deliver_password_reset_email(
    to_email: str,
    token: str
) -> None:

    try:
        sent = await send_password_reset_email(
            to_email=to_email,
            token=token
        )

    except Exception as error:
        logger.error(
            "Password reset delivery failed: %s",
            type(error).__name__
        )

        sent = False

    if sent:
        return

    from starlette.concurrency import run_in_threadpool

    await run_in_threadpool(
        clear_failed_reset_token,
        hash_reset_token(token)
    )

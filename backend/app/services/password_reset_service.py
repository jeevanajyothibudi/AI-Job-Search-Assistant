
import hashlib
import secrets

from datetime import datetime, timedelta, timezone


PASSWORD_RESET_EXPIRE_MINUTES = 15


def generate_reset_token() -> str:
    """Generate a cryptographically secure reset token."""
    return secrets.token_urlsafe(32)


def hash_reset_token(token: str) -> str:
    """Hash the reset token before storing it."""
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def get_reset_token_expiry() -> datetime:
    """Return the reset token expiration time."""
    return datetime.now(timezone.utc) + timedelta(
        minutes=PASSWORD_RESET_EXPIRE_MINUTES
    )


def is_reset_token_expired(
    expires_at: datetime | None
) -> bool:
    """Check whether the reset token has expired."""
    if expires_at is None:
        return True

    return datetime.now(timezone.utc) >= expires_at


import logging
from urllib.parse import urlencode

import httpx

from app.core.config import settings


logger = logging.getLogger(__name__)

BREVO_EMAIL_URL = "https://api.brevo.com/v3/smtp/email"


async def send_email(
    to_email: str,
    subject: str,
    text_content: str
) -> bool:

    if not (
        settings.BREVO_API_KEY.strip()
        and settings.BREVO_SENDER_EMAIL.strip()
    ):
        logger.error("Brevo configuration is missing")
        return False

    headers = {
        "api-key": settings.BREVO_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "sender": {
            "name": settings.BREVO_SENDER_NAME,
            "email": settings.BREVO_SENDER_EMAIL
        },
        "to": [
            {"email": to_email}
        ],
        "subject": subject,
        "textContent": text_content
    }

    try:
        async with httpx.AsyncClient(
            timeout=20.0
        ) as client:

            response = await client.post(
                BREVO_EMAIL_URL,
                headers=headers,
                json=payload
            )

        if response.status_code == 201:
            logger.info("Email accepted by Brevo")
            return True

        logger.warning(
            "Brevo email failed. Status: %s",
            response.status_code
        )

        return False

    except httpx.RequestError as error:
        logger.error(
            "Email request failed: %s",
            type(error).__name__
        )
        return False


async def send_password_reset_email(
    to_email: str,
    token: str
) -> bool:

    query = urlencode({"token": token})

    reset_url = (
        f"{settings.FRONTEND_URL.rstrip('/')}"
        f"/reset-password?{query}"
    )

    subject = "Reset your CareerQuest password"

    message = (
        "Hello!\n\n"
        "We received a request to reset your "
        "CareerQuest password.\n\n"
        f"Reset your password: {reset_url}\n\n"
        "This link expires in 15 minutes "
        "and can only be used once.\n\n"
        "If you did not request a password reset, "
        "please ignore this email.\n\n"
        "Regards,\n"
        "CareerQuest Team"
    )

    return await send_email(
        to_email=to_email,
        subject=subject,
        text_content=message
    )

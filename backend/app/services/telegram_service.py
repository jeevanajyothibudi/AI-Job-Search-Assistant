
import httpx
from app.core.config import settings


async def send_telegram_message(
    chat_id: int, message: str
) -> bool:

    if not settings.TELEGRAM_BOT_TOKEN:
        return False

    url = (
        "https://api.telegram.org/bot"
        f"{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                url,
                json={
                    "chat_id": chat_id,
                    "text": message
                }
            )

        return (
            response.is_success
            and response.json().get("ok", False)
        )

    except (httpx.HTTPError, ValueError):
        return False

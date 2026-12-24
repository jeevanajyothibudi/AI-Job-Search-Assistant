
import asyncio
import hashlib
from datetime import datetime, timezone

import httpx
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.user import User
from app.services.telegram_service import send_telegram_message


def link_account(chat_id, code):
    code_hash = hashlib.sha256(code.encode()).hexdigest()

    with SessionLocal() as db:
        user = db.query(User).filter(
            User.telegram_link_code == code_hash,
            User.telegram_link_expires_at > datetime.now(timezone.utc),
            User.telegram_chat_id.is_(None)
        ).with_for_update().first()

        if not user:
            return "Invalid, expired or already used linking code."

        existing = db.query(User).filter(
            User.telegram_chat_id == chat_id
        ).first()

        if existing:
            return "This Telegram account is already connected."

        user.telegram_chat_id = chat_id
        user.telegram_enabled = True
        user.telegram_link_code = None
        user.telegram_link_expires_at = None

        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return "Account linking conflict. Please try again."

        return (
            "Account connected successfully!\n"
            "AI Job Assistant Telegram alerts are enabled."
        )


async def main():
    if not settings.TELEGRAM_BOT_TOKEN:
        print("Telegram token is missing.")
        return

    url = (
        "https://api.telegram.org/bot"
        f"{settings.TELEGRAM_BOT_TOKEN}/getUpdates"
    )

    offset = 0
    print("Telegram listener started...")

    async with httpx.AsyncClient(timeout=40) as client:
        while True:
            try:
                response = await client.get(
                    url,
                    params={
                        "offset": offset,
                        "timeout": 30,
                        "allowed_updates": '["message"]'
                    }
                )

                data = response.json()

                if not data.get("ok"):
                    print("Telegram API error:", response.status_code)
                    await asyncio.sleep(5)
                    continue

                for update in data.get("result", []):
                    message = update.get("message", {})
                    chat = message.get("chat", {})
                    text = message.get("text", "")

                    if chat.get("type") == "private":
                        chat_id = chat["id"]

                        if text.startswith("/start "):
                            code = text.split(maxsplit=1)[1].strip()
                            reply = link_account(chat_id, code)
                            await send_telegram_message(chat_id, reply)

                        elif text == "/start":
                            await send_telegram_message(
                                chat_id,
                                "Generate a linking code in AI Job Assistant."
                            )

                    offset = update["update_id"] + 1

            except (httpx.HTTPError, ValueError):
                print("Telegram connection issue. Retrying...")
                await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())

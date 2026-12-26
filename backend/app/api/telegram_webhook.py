
import secrets

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.services.telegram_linking import link_account
from app.services.telegram_service import send_telegram_message


router = APIRouter(
    prefix="/telegram",
    tags=["Telegram Webhook"]
)


class TelegramChat(BaseModel):
    id: int
    type: str


class TelegramMessage(BaseModel):
    chat: TelegramChat
    text: str = ""


class TelegramUpdate(BaseModel):
    update_id: int
    message: TelegramMessage | None = None


@router.post("/webhook")
async def telegram_webhook(
    update: TelegramUpdate,
    secret_token: str = Header(
        default="",
        alias="X-Telegram-Bot-Api-Secret-Token"
    )
):
    # Verify Telegram webhook secret
    if not settings.TELEGRAM_WEBHOOK_SECRET:
        raise HTTPException(
            status_code=503,
            detail="Webhook is not configured"
        )

    if not secrets.compare_digest(
        secret_token.encode("utf-8"),
        settings.TELEGRAM_WEBHOOK_SECRET.encode("utf-8")
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid webhook secret"
        )

    message = update.message

    if not message or message.chat.type != "private":
        return {"ok": True}

    chat_id = message.chat.id
    text = message.text.strip()
    parts = text.split(maxsplit=1)

    if not parts or parts[0] != "/start":
        return {"ok": True}

    if len(parts) == 2:
        code = parts[1].strip()

        reply = await run_in_threadpool(
            link_account,
            chat_id,
            code
        )

    else:
        reply = (
            "Welcome to AI Job Assistant!\n\n"
            "Open CareerQuest and connect your Telegram account:\n"
            "https://ai-job-search-assistant-topaz.vercel.app"
        )

    sent = await send_telegram_message(chat_id, reply)

    if not sent:
        raise HTTPException(
            status_code=502,
            detail="Telegram reply failed"
        )

    return {"ok": True}

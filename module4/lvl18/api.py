from contextlib import asynccontextmanager
import logging

from aiogram.types import Update
from fastapi import FastAPI, HTTPException, Header, Request, Response

from bot import bot, dp, COMMANDS
from config import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(api: FastAPI):
    await bot.set_my_commands(COMMANDS)
    await bot.set_webhook(
        settings.webhook_url,
        secret_token=settings.webhook_secret,
        allowed_updates=["message", "callback_query"],
        drop_pending_updates=True
    )
    logger.info(f"Вебхук: {settings.webhook_url}")
    
    yield
    
    await bot.delete_webhook()
    await bot.session.close()
    
    
app = FastAPI(lifespan=lifespan)


@app.post(f"/{settings.webhook_path}")
async def webhook(
        request: Request,
        x_telegram_bot_api_secret_token: str = Header(default="")
    ):
    if not settings.webhook_secret == x_telegram_bot_api_secret_token:
        raise HTTPException(status_code=403)
    
    update = Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"status": "ok"}


@app.get("/health")
async def health():
    return {"status": "ok"}
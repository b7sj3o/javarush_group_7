import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from tg import client
from handlers import (
    get_history_count,
    send_message,
    get_messages
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await client.start()
    print("Telethon-клієнт запущено...")
    yield
    await client.disconnect()
    print("Telethon-клієнт зупинено.")


app = FastAPI(lifespan=lifespan)


@app.post("/send-message")
async def send_telegram_message(user: str|int, message: str):
    await send_message(user, message)
    return {"status": "Повідомлення надіслано"}


@app.get("/get-messages")
async def send_telegram_message(chat: str|int, keywords: str, limit: int = 10):
    result, count = await get_messages(chat, keywords.split(","), limit)
    return {
        "results": result,
        "messages_read": count
    }
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
import uvicorn

from handlers import router
from config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

COMMANDS = [
    BotCommand(command="start", description="Почати"),
    BotCommand(command="weather", description="Погода: /weather Київ"),
    BotCommand(command="rate", description="Курс НБУ: /rate EUR"),
    BotCommand(command="trip", description="Країна: /trip PL"),
    BotCommand(command="help", description="Допомога"),
]

bot = Bot(token=settings.bot_token)
dp = Dispatcher()
dp.include_router(router)


async def run():
    await bot.set_my_commands(COMMANDS)
    await dp.start_polling(bot)
    
    
if __name__ == "__main__":
    try:
        print("Бот запущений")
        # asyncio.run(run())
        uvicorn.run("api:app")
    except KeyboardInterrupt:
        print("Бота зупинено")
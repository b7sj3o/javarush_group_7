from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from services import get_weather

router = Router()


@router.message(Command("weather"))
async def weather(message: Message, command: CommandObject):
    if not command.args:
        await message.answer("Вкажи місто. Приклад: /weather Київ")
        return
    await message.answer(await get_weather(command.args))

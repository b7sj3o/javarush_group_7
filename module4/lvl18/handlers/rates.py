from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from keyboards.reply import BTN_RATE
from services import get_rate

router = Router()

@router.message(Command("rate"))
async def rate(message: Message, command: CommandObject):
    await message.answer(await get_rate(command.args or "USD"))


@router.message(F.text == BTN_RATE)
async def rate_button(message: Message):
    await message.answer(await get_rate("USD"))

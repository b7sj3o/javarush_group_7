import logging

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from keyboards.reply import BTN_HELP, main_menu

router = Router()
logger = logging.getLogger(__name__)

HELP_TEXT = (
    "Я подорожній бот ✈️\n\n"
    "/weather Львів — погода в місті\n"
    "/rate EUR — курс валюти НБУ\n"
    "/trip PL — країна: столиця, погода, курс\n"
    "Або тисни кнопки внизу 👇"
)


@router.message(CommandStart())
async def start(message: Message):
    logger.info(f"/start від {message.from_user.full_name} (id {message.from_user.id})")
    await message.answer(f"Привіт, {message.from_user.first_name}! 👋\n\n{HELP_TEXT}", reply_markup=main_menu())


@router.message(Command("help"))
@router.message(F.text == BTN_HELP)
async def help_command(message: Message):
    await message.answer(HELP_TEXT)

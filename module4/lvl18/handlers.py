import logging

from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message


router = Router()
logger = logging.getLogger(__name__)
 

@router.message(CommandStart())
async def start(message: Message):
    await message.answer(f"Привіт, {message.from_user.first_name}!")
    
    
@router.message(F.text)
async def echo(message: Message):
    await message.answer(message.text)
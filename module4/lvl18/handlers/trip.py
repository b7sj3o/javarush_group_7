from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message

from keyboards.inline import countries_keyboard
from keyboards.reply import BTN_TRIP
from services import get_trip

router = Router()


@router.message(Command("trip"))
async def trip(message: Message, command: CommandObject):
    if not command.args:
        await message.answer("Обери країну або напиши /trip PL", reply_markup=countries_keyboard())
        return
    await message.answer(await get_trip(command.args))


@router.message(F.text == BTN_TRIP)
async def trip_button(message: Message):
    await message.answer("Обери країну:", reply_markup=countries_keyboard())


@router.callback_query(F.data.startswith("trip:"))
async def trip_callback(callback: CallbackQuery):
    code = callback.data.split(":")[1]
    await callback.answer("Шукаю...")
    await callback.message.answer(await get_trip(code))

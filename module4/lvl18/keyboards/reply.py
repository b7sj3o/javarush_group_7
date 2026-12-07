from aiogram.types import ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder

# Reply-кнопка надсилає свій текст, тож хендлери ловлять саме ці рядки: F.text == BTN_RATE
BTN_TRIP = "🌍 Куди поїхати"
BTN_RATE = "💵 Курс долара"
BTN_HELP = "ℹ️ Допомога"


def main_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text=BTN_TRIP)
    builder.button(text=BTN_RATE)
    builder.button(text=BTN_HELP)
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)

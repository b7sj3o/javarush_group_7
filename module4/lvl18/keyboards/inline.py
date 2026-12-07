from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

COUNTRIES = {
    "PL": "🇵🇱 Польща",
    "DE": "🇩🇪 Німеччина", 
    "IT": "🇮🇹 Італія",
    "ES": "🇪🇸 Іспанія", 
    "GB": "🇬🇧 Британія", 
    "US": "🇺🇸 США"
}


def countries_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for code, title in COUNTRIES.items():
        builder.button(text=title, callback_data=f"trip:{code}")
    builder.adjust(2)
    return builder.as_markup()

from aiogram import Router

from handlers import fallback, rates, start, trip, weather

router = Router()
router.include_routers(start.router, weather.router, rates.router, trip.router, fallback.router)

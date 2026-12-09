import asyncio
import logging

import httpx

from app.config import settings
from app.external.errors import ExternalServiceError

logger = logging.getLogger(__name__)

client = httpx.AsyncClient(timeout=settings.http_timeout)


async def fetch_rates() -> dict[str, float]:
    """Курси НБУ: скільки гривень коштує одиниця валюти."""
    last_error: Exception | None = None
    for attempt in range(1, settings.retries + 1):
        try:
            response = await client.get(settings.nbu_url, params={"json": ""})
            response.raise_for_status()
            rates = {item["cc"]: item["rate"] for item in response.json()}
            return rates | {"UAH": 1.0}
        except (httpx.TimeoutException, httpx.NetworkError) as e:
            last_error = e  # таймаут, DNS, обрив з'єднання: є сенс повторити
        except httpx.HTTPStatusError as e:
            if e.response.status_code < 500:
                raise ExternalServiceError() from e  # 4xx: повтор не допоможе
            last_error = e  # 5xx: у них щось зламалось, можливо, ненадовго

        logger.warning(f"НБУ: спроба {attempt}/{settings.retries} не вдалася: {last_error!r}")
        if attempt < settings.retries:
            await asyncio.sleep(settings.retry_delay * 2 ** (attempt - 1))  # 0.5 с, 1 с, ...

    raise ExternalServiceError() from last_error


async def convert(amount: float, from_currency: str, to_currency: str) -> float:
    if from_currency == to_currency:
        return amount
    rates = await fetch_rates()
    return round(amount * rates[from_currency] / rates[to_currency], 2)

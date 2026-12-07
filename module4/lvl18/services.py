import httpx


client = httpx.AsyncClient(timeout=5)

COUNTRY_QUERY = "query($code: ID!) { country(code: $code) { name capital currency emoji } }"


async def get_rate(currency: str) -> str:
    try:
        response = await client.get(
            "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange", params={"valcode": currency.upper(), "json": ""}
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            return f"НБУ не знає валюту {currency.upper()}"
        rate = data[0]
        return f"💱 1 {rate['cc']} ({rate['txt']}) = {rate['rate']} грн на {rate['exchangedate']}"
    except httpx.HTTPError:
        return "НБУ зараз не відповідає, спробуйте пізніше"


async def get_trip(code: str) -> str:
    try:
        response = await client.post(
            "https://countries.trevorblades.com/", json={"query": COUNTRY_QUERY, "variables": {"code": code.upper()}}
        )
        response.raise_for_status()
        country = response.json()["data"]["country"]
    except httpx.HTTPError:
        return "Довідник країн зараз недоступний"
    if country is None:
        return f"Країни з кодом {code.upper()} не існує. Приклад: /trip PL"

    lines = [f"{country['emoji']} {country['name']}", f"Столиця: {country['capital'] or '—'}"]
    if country["capital"]:
        lines.append(await get_weather(country["capital"]))
    if country["currency"]:
        lines.append(await get_rate(country["currency"].split(",")[0]))
    return "\n".join(lines)


async def get_weather(city: str) -> str:
    try:
        found = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search", params={"name": city, "count": 1, "language": "uk"}
        )
        found.raise_for_status()
        results = found.json().get("results")
        if not results:
            return f"Не знайшов місто «{city}» 🤷"
        place = results[0]
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": place["latitude"], "longitude": place["longitude"], "current": "temperature_2m,wind_speed_10m"},
        )
        response.raise_for_status()
        current = response.json()["current"]
        return f"🌤 {place['name']}: {current['temperature_2m']}°C, вітер {current['wind_speed_10m']} км/год"
    except httpx.HTTPError:
        return "Сервіс погоди зараз недоступний, спробуйте пізніше"

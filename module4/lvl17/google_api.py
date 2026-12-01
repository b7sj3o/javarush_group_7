import asyncio
from datetime import datetime, timezone

from google.auth.exceptions import RefreshError
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import settings


class GoogleApiError(Exception):
    """Помилка одного API: показуємо її в блоці дашборду, решта блоків працює."""


class TokenExpired(Exception):
    """Токен Google протермінований або відкликаний."""
    

def build_service(api: str, version: str, token: str):
    """Клієнт API з токеном КОРИСТУВАЧА (а не сервісного акаунта, як на слайді 4)."""
    credentials = Credentials(token=token)
    return build(api, version, credentials=credentials, cache_discovery=False)


async def run(request) -> dict:
    """Виконати запит у потоці й перекласти помилки Google на наші."""
    try:
        return await asyncio.to_thread(request.execute)
    except RefreshError as e:
        # 401 від Google: бібліотека пробує оновити токен, а refresh_token у нас немає
        raise TokenExpired() from e
    except HttpError as e:
        status = e.resp.status
        if status == 401:
            raise TokenExpired() from e
        if status == 403:
            raise GoogleApiError(
                f"403: немає доступу. Перевір, чи дозволено scope при вході "
                f"і чи увімкнено API в Cloud Console. Google: {e.reason}"
            ) from e
        if status == 404:
            raise GoogleApiError(f"404: не знайдено (ID таблиці?). Google: {e.reason}") from e
        if status == 429:
            raise GoogleApiError("429: перевищено ліміт запитів, спробуй за хвилину") from e
        raise GoogleApiError(f"{status}: {e.reason}") from e
    except OSError as e:  # мережа: таймаут, DNS
        raise GoogleApiError(f"Мережа: {e!r}") from e
    
    
async def list_drive_files(token: str, limit: int = 5) -> list[dict]:
    service = build_service("drive", "v3", token)
    request = service.files().list(
        pageSize=limit,
        orderBy="modifiedTime desc",
        fields="files(id, name, mimeType, modifiedTime, webViewLink, iconLink)",
    )
    result = await run(request)
    return result.get("files", [])


async def list_events(token: str, limit: int = 5) -> list[dict]:
    service = build_service("calendar", "v3", token)
    now = datetime.now(timezone.utc).isoformat()
    request = service.events().list(
        calendarId="primary",
        timeMin=now,  # лише майбутні
        maxResults=limit,
        singleEvents=True,  # розгорнути повторювані події
        orderBy="startTime",
    )
    result = await run(request)
    events = []
    for item in result.get("items", []):
        start = item["start"].get("dateTime", item["start"].get("date"))  # date — подія на весь день
        events.append({"summary": item.get("summary", "(без назви)"), "start": start, "link": item.get("htmlLink")})
    return events


def _check_sheet():
    if not settings.sheet_id:
        raise GoogleApiError("SHEET_ID не заданий у .env")
    
    

async def read_logins(token: str, limit: int = 5) -> list[list[str]]:
    """Останні рядки журналу входів."""
    _check_sheet()
    service = build_service("sheets", "v4", token)
    request = service.spreadsheets().values().get(
        spreadsheetId=settings.sheet_id,
        range=f"{settings.sheet_name}!A:C",
    )
    result = await run(request)
    return result.get("values", [])[-limit:]


async def append_login(token: str, row: list[str]) -> None:
    """Дописати рядок у кінець таблиці (як append_to_sheet на слайді)."""
    _check_sheet()
    service = build_service("sheets", "v4", token)
    request = service.spreadsheets().values().append(
        spreadsheetId=settings.sheet_id,
        range=f"{settings.sheet_name}!A1",
        valueInputOption="RAW",
        insertDataOption="INSERT_ROWS",
        body={"values": [row]},
    )
    await run(request)
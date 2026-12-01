import asyncio
import secrets
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

import two_factor
from auth import (
    SESSION_COOKIE,
    STATE_COOKIE,
    LoginRequired,
    OAuthError,
    build_login_url,
    create_session,
    exchange_code,
    get_user,
    get_userinfo,
    read_session,
)
from config import settings
from google_api import (
    GoogleApiError,
    TokenExpired,
    append_login,
    list_drive_files,
    list_events,
    read_logins,
)



@asynccontextmanager
async def lifespan(app: FastAPI):
    # один httpx-клієнт на весь застосунок, як на L16
    app.state.http = httpx.AsyncClient(timeout=settings.timeout)
    yield
    await app.state.http.aclose()


app = FastAPI(title="Мій Google-дашборд", lifespan=lifespan)
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
app.include_router(two_factor.router)


def get_http(request: Request) -> httpx.AsyncClient:
    return request.app.state.http


HttpDep = Annotated[httpx.AsyncClient, Depends(get_http)]
UserDep = Annotated[dict, Depends(get_user)]


@app.exception_handler(LoginRequired)
async def login_required_handler(request: Request, exc: LoginRequired):
    # стара кука більше не потрібна: видаляємо й відправляємо входити знову
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie(SESSION_COOKIE)
    return response


@app.get("/")
async def index(request: Request):
    user = read_session(request.cookies.get(SESSION_COOKIE))
    return templates.TemplateResponse(request, "index.html", {"user": user, "error": None})


@app.get("/login")
async def login():
    state = secrets.token_urlsafe(16)
    response = RedirectResponse(build_login_url(state))  # 307 на accounts.google.com
    # state запам'ятовуємо в куці, щоб у callback переконатися, що вхід почали МИ
    response.set_cookie(STATE_COOKIE, state, max_age=600, httponly=True, samesite="lax")
    return response


@app.get("/auth/callback")
async def auth_callback(
    request: Request,
    http: HttpDep,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
):
    # користувач натиснув «Скасувати» або він не в списку тестових: ?error=access_denied
    if error:
        context = {"user": None, "error": f"Google повернув помилку: {error}"}
        return templates.TemplateResponse(request, "index.html", context, status_code=400)

    if not code or not state or state != request.cookies.get(STATE_COOKIE):
        # найчастіша причина на localhost: відкрили 127.0.0.1:8000, а Google повернув на localhost:8000,
        # і кука state лишилась на іншому «сайті»
        raise HTTPException(
            status_code=400,
            detail="Невірний state: відкрийте http://localhost:8000 (не 127.0.0.1) і почніть вхід з /login",
        )

    try:
        token = await exchange_code(http, code)
        userinfo = await get_userinfo(http, token["access_token"])
    except OAuthError as e:
        context = {"user": None, "error": f"Вхід не вдався: {e}"}
        return templates.TemplateResponse(request, "index.html", context, status_code=400)

    # журнал входів у Google Sheets; не вийшло — вхід не ламаємо
    row = [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), userinfo["email"], userinfo.get("name", "")]
    try:
        await append_login(token["access_token"], row)
    except (GoogleApiError, TokenExpired) as e:
        print(f"Не вдалося записати вхід у таблицю: {e!r}")

    response = RedirectResponse("/dashboard", status_code=303)
    response.set_cookie(
        SESSION_COOKIE,
        create_session(userinfo, token),
        max_age=int(token.get("expires_in", 3600)),
        httponly=True,  # JavaScript сторінки куку не бачить
        samesite="lax",
    )
    response.delete_cookie(STATE_COOKIE)
    return response


@app.get("/create_row")
async def create_sheet_row(user: UserDep):
    row = [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), user["sub"], user.get("name", "")]
    try:
        await append_login(user["google_token"], row)
        
    except (GoogleApiError, TokenExpired) as e:
        print(f"Не вдалося записати вхід у таблицю: {e!r}")

    return RedirectResponse("/dashboard")
        
        

async def load(coro) -> dict:
    """Один блок дашборду: або дані, або текст помилки."""
    try:
        return {"data": await coro, "error": None}
    except GoogleApiError as e:
        return {"data": None, "error": str(e)}


@app.get("/dashboard")
async def dashboard(request: Request, user: UserDep):
    token = user["google_token"]
    try:
        # три API паралельно: кожен у своєму потоці
        files, events, logins = await asyncio.gather(
            load(list_drive_files(token)),
            load(list_events(token)),
            load(read_logins(token)),
        )
    except TokenExpired:
        raise LoginRequired()

    context = {
        "user": user,
        "files": files,
        "events": events,
        "logins": logins,
    }
    return templates.TemplateResponse(request, "dashboard.html", context)


@app.get("/logout")
async def logout():
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie(SESSION_COOKIE)
    return response

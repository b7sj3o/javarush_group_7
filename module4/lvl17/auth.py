import time
from urllib.parse import urlencode

import httpx
import jwt
from fastapi import Request

from config import settings


GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"

# Що саме просимо в користувача. Кожен scope Google покаже на екрані згоди.
SCOPES = [
    "openid",
    "email",
    "profile",
    "https://www.googleapis.com/auth/drive.metadata.readonly",  # лише назви файлів, не вміст
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/spreadsheets",  # читати й писати таблиці
]

SESSION_COOKIE = "session"
STATE_COOKIE = "oauth_state"


class OAuthError(Exception):
    """Google не віддав токен або дані користувача."""


class LoginRequired(Exception):
    """Немає сесії або токен Google більше не діє: треба увійти знову."""
    

def build_login_url(state: str) -> str:
    """Адреса сторінки входу Google з усіма параметрами."""
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.redirect_uri,  # має збігатися з Cloud Console символ у символ
        "response_type": "code",  # хочемо одноразовий код, а не токен одразу
        "scope": " ".join(SCOPES),
        "state": state,  # захист від CSRF: повернеться назад у callback
        "access_type": "online",  # "offline" — щоб отримати ще й refresh_token
        "include_granted_scopes": "true",
        "prompt": "consent",  # щоразу показувати екран згоди (зручно на парі)
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"

def _error_text(response: httpx.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        return f"{response.status_code}: {response.text[:200]}"
    return f"{body.get('error')}: {body.get('error_description', '')}"


async def exchange_code(http: httpx.AsyncClient, code: str) -> dict:
    """Міняємо одноразовий code на access_token (запит сервер → сервер)."""
    data = {
        "code": code,
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,  # секрет бачить лише наш сервер
        "redirect_uri": settings.redirect_uri,
        "grant_type": "authorization_code",
    }
    try:
        response = await http.post(GOOGLE_TOKEN_URL, data=data)
    except httpx.RequestError as e:
        raise OAuthError(f"Google недоступний: {e!r}") from e
    if response.status_code != 200:
        # типові: redirect_uri_mismatch, invalid_grant (код уже використано), invalid_client
        raise OAuthError(_error_text(response))
    return response.json()  # access_token, expires_in, scope, token_type, id_token


async def get_userinfo(http: httpx.AsyncClient, access_token: str) -> dict:
    """Хто увійшов: email, ім'я, аватар (завдяки scope openid email profile)."""
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        response = await http.get(GOOGLE_USERINFO_URL, headers=headers)
    except httpx.RequestError as e:
        raise OAuthError(f"Google недоступний: {e!r}") from e
    if response.status_code != 200:
        raise OAuthError(_error_text(response))
    return response.json()  # sub, email, name, picture, ..


def create_session(userinfo: dict, token: dict) -> str:
    """Наш JWT: хто це + токен Google. Живе стільки ж, скільки токен Google."""
    payload = {
        "sub": userinfo["email"],
        "name": userinfo.get("name", userinfo["email"]),
        "picture": userinfo.get("picture", ""),
        "google_token": token["access_token"],
        "scopes": token.get("scope", ""),  # що користувач РЕАЛЬНО дозволив
        "exp": int(time.time()) + int(token.get("expires_in", 3600)),
    }
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def read_session(value: str | None) -> dict | None:
    if not value:
        return None
    try:
        return jwt.decode(value, settings.secret_key, algorithms=["HS256"])
    except jwt.PyJWTError:  # підпис не той або exp минув
        return None
    
    
def get_user(request: Request) -> dict:
    """Залежність FastAPI: користувач із куки або редірект на /login."""
    user = read_session(request.cookies.get(SESSION_COOKIE))
    if user is None:
        raise LoginRequired()
    return user
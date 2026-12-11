from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pwdlib import PasswordHash
from pydantic import BaseModel

from app.config import settings

ALGORITHM = "HS256"
COOKIE_NAME = "access_token"

password_hash = PasswordHash.recommended()

# «Користувачі» в пам'яті: логін -> хеш пароля
users: dict[str, str] = {
    "vitalik": password_hash.hash("123456"),
    "taras": password_hash.hash("taras123"),
}

router = APIRouter(tags=["auth"])


class LoginIn(BaseModel):
    username: str
    password: str


def create_access_token(username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_minutes)
    return jwt.encode({"sub": username, "exp": expire}, settings.secret_key.get_secret_value(), algorithm=ALGORITHM)


async def get_current_user(access_token: Annotated[str | None, Cookie()] = None) -> str:
    if access_token is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Спершу увійдіть")
    try:
        payload = jwt.decode(access_token, settings.secret_key.get_secret_value(), algorithms=[ALGORITHM])
    except jwt.InvalidTokenError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалідний або прострочений токен",
        ) from error
    return payload["sub"]


CurrentUser = Annotated[str, Depends(get_current_user)]


@router.post("/login")
async def login(data: LoginIn, response: Response) -> dict:
    hashed = users.get(data.username)
    if hashed is None or not password_hash.verify(data.password, hashed):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неправильний логін або пароль")
    response.set_cookie(
        COOKIE_NAME,
        create_access_token(data.username),
        max_age=settings.access_token_minutes * 60,
        httponly=True,  # JavaScript цю кукі не бачить: document.cookie її не покаже
        samesite="lax",
        secure=settings.cookie_secure,  # True: браузер шле кукі лише по HTTPS
    )
    return {"username": data.username}


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME)


@router.get("/me")
async def me(user: CurrentUser) -> dict:
    return {"username": user}

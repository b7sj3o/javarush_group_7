"""Бонус: 2FA як у Google Authenticator (TOTP: код із 6 цифр, що змінюється кожні 30 с)."""

from pathlib import Path
from typing import Annotated

import pyotp
import qrcode
import qrcode.image.svg
from fastapi import APIRouter, Depends, Form, Request
from fastapi.templating import Jinja2Templates

from auth import get_user

router = APIRouter(prefix="/2fa", tags=["2FA"])
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

# Секрети тримаємо в пам'яті: на парі БД не потрібна.
# У справжньому проєкті — колонка totp_secret у таблиці users.
secrets_by_email: dict[str, str] = {}

UserDep = Annotated[dict, Depends(get_user)]


def make_qr_svg(text: str) -> str:
    image = qrcode.make(text, image_factory=qrcode.image.svg.SvgPathImage)
    return image.to_string(encoding="unicode")


@router.get("/setup")
async def setup(request: Request, user: UserDep):
    email = user["sub"]
    secret = secrets_by_email.setdefault(email, pyotp.random_base32())
    # otpauth://totp/... — саме це «читає» Google Authenticator з QR-коду
    uri = pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name="FastAPI Google Demo")
    context = {"user": user, "secret": secret, "qr_svg": make_qr_svg(uri), "result": None}
    return templates.TemplateResponse(request, "two_factor.html", context)


@router.post("/verify")
async def verify(request: Request, user: UserDep, code: Annotated[str, Form()]):
    secret = secrets_by_email.get(user["sub"])
    # valid_window=1: приймаємо й попередній/наступний код (годинники телефона і сервера розходяться)
    ok = secret is not None and pyotp.TOTP(secret).verify(code.strip(), valid_window=1)
    context = {"user": user, "secret": secret, "qr_svg": None, "result": ok}
    return templates.TemplateResponse(request, "two_factor.html", context)

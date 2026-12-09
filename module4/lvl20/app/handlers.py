import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.errors import AppError


# {
#     "success": False,
#     "message": "",
#     "errors": [],
# }

logger = logging.getLogger(__name__)

def error_response(status_code: int, message: str, errors: list[dict] | None = None, headers: dict | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "message": message,
            "errors": errors or []
        },
        headers=headers
    )
    
    
def install_error_handlers(app: FastAPI):
    # 1. Обробка кастомних app помилок
    @app.exception_handler(AppError)
    async def app_errors_handler(request: Request, exc: AppError) -> JSONResponse:
        text = f"{request.method} {request.url.path} {exc.status_code}: {exc.message}"
        if exc.status_code >= 500:
            logger.error(text, exc_info=exc)  # наша 5xx: потрібен traceback
        else:
            logger.warning(text)
        
        return error_response(exc.status_code, exc.message, exc.errors)
    
    # 2. Обробка всіх вийнятків fastapi
    @app.exception_handler(StarletteHTTPException)
    async def fastapi_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        logger.warning(f"{request.method} {request.url.path} {exc.status_code}: {exc.detail}")
        return error_response(exc.status_code, exc.detail, headers=exc.headers)
    
    # 3. Обробка помилок валідації
    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        errors = [
            # loc виглядає як ("body", "amount") або ("path", "user_id"): перший елемент відкидаємо
            {"field": ".".join(str(part) for part in error["loc"][1:]), "message": error["msg"]}
            for error in exc.errors()
        ]
        logger.warning(f"{request.method} {request.url.path} 422: {errors}")
        return error_response(422, "Помилка валідації", errors)
    
    # 4. Всі інші помилки
    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        logger.error(f"{request.method} {request.url.path} 500: {exc!r}", exc_info=exc)
        return error_response(500, "Сталася внутрішня помилка сервера")
from app.errors import AppError


class ExternalServiceError(AppError):
    status_code = 503
    message = "Сервіс тимчасово недоступний"

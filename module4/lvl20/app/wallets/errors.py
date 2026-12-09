from app.errors import AppError


class WalletNotFound(AppError):
    status_code = 404
    message = "Гаманець не знайдено"


class InsufficientFunds(AppError):
    status_code = 400
    message = "Недостатньо коштів"


class SameWalletTransfer(AppError):
    status_code = 400
    message = "Не можна переказати гроші на той самий гаманець"

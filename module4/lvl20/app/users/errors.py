from app.errors import AppError


class UserNotFound(AppError):
    status_code = 404
    message = "Користувача не знайдено"
    

class UserAlreadyExists(AppError):
    status_code = 409
    message = "Користувача з таким email вже існує"
    
    
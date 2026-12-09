class AppError(Exception):
    
    status_code: int = 500
    message: str = "Внутрішня помилка сервера"
    
    def __init__(self, message: str|None = None, errors: list[dict] | None = None):
        self.message = message or self.message
        self.errors = errors or []
        super().__init__(self.message)
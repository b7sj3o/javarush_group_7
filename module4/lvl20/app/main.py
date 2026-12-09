import uvicorn
from fastapi import FastAPI

from app.users.router import router as users_router
from app.wallets.router import router as wallets_router
from app.handlers import install_error_handlers
from app.logging_config import setup_logging
from app.middleware import RequestLogMiddleware

async def bug():
    return {"result": 1/0}


def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI()
    install_error_handlers(app)
    app.add_middleware(RequestLogMiddleware)
    app.include_router(users_router)
    app.include_router(wallets_router)
    app.add_api_route("/bug", bug)
    return app


app = create_app()



def main() -> None:
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    main()
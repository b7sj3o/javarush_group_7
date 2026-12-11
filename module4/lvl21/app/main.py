import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth import router as auth_router
from app.config import settings
from app.notes import router as notes_router


def create_app() -> FastAPI:
    app = FastAPI(title="Нотатки")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,  # список із .env, без «*»
        allow_credentials=True,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type"],
    )
    app.include_router(auth_router)
    app.include_router(notes_router)
    return app


app = create_app()

def main() -> None:
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    main()

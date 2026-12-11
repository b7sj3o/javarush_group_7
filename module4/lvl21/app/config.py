from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    secret_key: SecretStr
    access_token_minutes: int = 30
    cors_origins: list[str] = ["http://localhost:5500"]
    cookie_secure: bool = False  # на проді з HTTPS — true


settings = Settings()
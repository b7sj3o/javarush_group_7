from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    bot_token: str
    
    webhook_base_url: str
    webhook_path: str
    webhook_secret: str
    
    @property
    def webhook_url(self) -> str:
        return f"{self.webhook_base_url.rstrip("/")}/{self.webhook_path}"


settings = Settings()

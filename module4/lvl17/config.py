from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    google_client_id: str = ""
    google_client_secret: str = ""
    redirect_uri: str = "http://localhost:8000/auth/callback"

    sheet_id: str = ""
    sheet_name: str = "Sheet1"

    secret_key: str = "awsawssawesWNAsn@AU:F8nS*A@&:SNAsawsyou"

    timeout: float = 10


settings = Settings()

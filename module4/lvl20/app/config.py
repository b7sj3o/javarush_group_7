from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    nbu_url: str = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange"
    http_timeout: float = 5 
    retries: int = 3 
    retry_delay: float = 0.5 


settings = Settings()

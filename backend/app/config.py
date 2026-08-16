from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./finans.db"
    secret_key: str = "dev-secret-change-in-production"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 1
    refresh_token_remember_me_expire_days: int = 30
    allowed_origins: str = "http://localhost:5173"
    goldapi_key: str = ""  # boşsa mock altın fiyatı kullanılır (bkz. services/external_apis/gold.py)
    evds_api_key: str = ""  # boşsa mock TÜFE endeksi kullanılır (bkz. services/external_apis/tcmb_cpi.py)


settings = Settings()

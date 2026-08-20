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

    # SMTP boşsa (smtp_host="") gerçek email gönderilmez, konsola loglanır — bkz. services/email.py
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "Finans Paneli <no-reply@finans-paneli.local>"
    smtp_use_tls: bool = True
    frontend_url: str = "http://localhost:5173"


settings = Settings()

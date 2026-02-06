from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "dev"
    app_name: str = "CheckBonus"
    database_url: str = "sqlite:///./checkbonus.db"

    # Integrations
    feishu_webhook_url: str = ""
    feishu_app_id: str = ""
    feishu_app_secret: str = ""
    feishu_download_enabled: bool = True
    feishu_verification_token: str = ""
    ocr_mode: str = "mock"  # mock|remote
    draw_source_mode: str = "mock"  # mock|remote
    draw_source_url_template: str = ""
    draw_source_timeout_seconds: int = 8
    draw_source_retry_times: int = 3
    draw_cache_ttl_seconds: int = 600

    # Jobs
    scheduler_enabled: bool = True
    check_interval_minutes: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_prefix="", extra="ignore")


settings = Settings()

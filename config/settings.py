from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # GigaChat
    gigachat_credentials: str = ""
    gigachat_scope: str = "GIGACHAT_API_PERS"
    gigachat_model: str = "GigaChat"
    gigachat_timeout: float = 30.0
    gigachat_max_retries: int = 2
    gigachat_ca_bundle_file: str = ""
    
    # App
    app_env: str = "dev"
    log_level: str = "INFO"


settings = Settings()
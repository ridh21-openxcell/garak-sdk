# garak_service/app/core/config.py
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Garak and environment
    GARAK_REPORT_DIR: str = "/home/ubuntu/.local/share/garak/garak_runs/"
    GARAK_DEFAULT_MODEL_TYPE: str = "huggingface"
    GARAK_DEFAULT_MODEL_NAME: str = "gpt2"
    # Web
    CORS_ALLOW_ORIGINS: List[str] = ["*"]
    # Security: simple token for protected endpoints (optional)
    API_TOKEN: str | None = None
    # Garak CLI binary (use "python -m garak" by default)
    GARAK_CLI_CMD: str = "garak"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()

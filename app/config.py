"""Application configuration via pydantic-settings."""

from typing import List

from pydantic import model_validator
from pydantic_settings import BaseSettings
from functools import lru_cache

DEFAULT_SECRET_KEY = "change-me-in-production"


class Settings(BaseSettings):
    # App
    APP_NAME: str = "My Blog"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str = "sqlite:///./blog.db"

    # JWT
    SECRET_KEY: str = DEFAULT_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Redis
    REDIS_URL: str = ""

    # Upload
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE: int = 5 * 1024 * 1024  # 5MB
    ALLOWED_EXTENSIONS: str = ".jpg,.jpeg,.png,.gif,.webp"

    # CORS
    CORS_ORIGINS: str = '["http://localhost:3000","http://localhost:8000"]'

    @model_validator(mode="after")
    def _check_secret_key(self) -> "Settings":
        """生产环境（DEBUG=False）使用默认 SECRET_KEY 时 fail-fast。"""
        if not self.DEBUG and self.SECRET_KEY == DEFAULT_SECRET_KEY:
            raise ValueError(
                "DEBUG=False 时必须通过环境变量/.env 设置非默认的 SECRET_KEY，"
                "否则任何人都能伪造 JWT。"
            )
        return self

    @property
    def cors_origins_list(self) -> List[str]:
        import json
        return json.loads(self.CORS_ORIGINS)

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
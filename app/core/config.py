from pydantic import AnyUrl, Field, SkipValidation
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Environment
    ENV: str = "development"

    # Database
    DATABASE_URL: str

    # JWT
    ALGORITHM: str = "HS256"
    SECRET_KEY: SkipValidation[str] = Field(..., min_length=32)
    ACCESS_TOKEN_EXPIRE: int = 60

    # Encryption
    FERNET_KEY: SkipValidation[str] = Field(..., min_length=44, max_length=44)

    # Email
    EMAIL_VERIFICATION_EXPIRE: int = 30

    # Upload
    FILE_MAX_SIZE_MB: int = 5
    FILE_STORAGE_PATH: str = "private_uploads"
    FILE_ALLOWED_EXTENSIONS: str = "pdf,jpg,jpeg,png"

    # CORS
    CORS_ORIGINS: list = ["*"]

    # SMTP
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_FROM: Optional[str] = None
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
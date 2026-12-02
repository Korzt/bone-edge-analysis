"""Application configuration loaded from environment variables."""

import os


class Config:
    """Centralised application configuration."""

    UPLOAD_MAX_SIZE: int = int(os.environ.get("UPLOAD_MAX_SIZE", str(10 * 1024 * 1024)))
    MAX_IMAGE_DIMENSION: int = int(os.environ.get("MAX_IMAGE_DIMENSION", "4096"))
    ALLOWED_EXTENSIONS: frozenset[str] = frozenset({"png", "jpg", "jpeg"})
    REQUEST_TIMEOUT: int = int(os.environ.get("REQUEST_TIMEOUT", "30"))
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = os.environ.get("LOG_FORMAT", "json")
    FLASK_ENV: str = os.environ.get("FLASK_ENV", "production")

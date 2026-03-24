"""
Application configuration using Pydantic Settings.
All values can be overridden via environment variables or a .env file.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "OpenStack VM Lifecycle API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # OpenStack connection (optional - falls back to mock mode)
    OS_AUTH_URL: Optional[str] = None
    OS_USERNAME: Optional[str] = None
    OS_PASSWORD: Optional[str] = None
    OS_PROJECT_NAME: Optional[str] = None
    OS_USER_DOMAIN_NAME: str = "Default"
    OS_PROJECT_DOMAIN_NAME: str = "Default"

    # Mock mode (True when no real OpenStack is available)
    MOCK_MODE: bool = True

    # API settings
    API_RATE_LIMIT: int = 100  # requests per minute

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./carbon.db"
    GEMINI_API_KEY: str = "YOUR_GEMINI_API_KEY"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Allows loading from .env file if it exists
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

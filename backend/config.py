from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database settings
    DATABASE_URL: str = "sqlite:///./todo_app.db"

    # JWT settings
    BETTER_AUTH_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    # App settings
    API_V1_STR: str = "/api"
    PROJECT_NAME: str = "Todo App Backend"

    # CORS settings
    FRONTEND_URL: str = "http://localhost:3000"

    # Better Auth settings
    BETTER_AUTH_URL: Optional[str] = "http://localhost:3000"

    # Cohere API settings for AI Chatbot
    COHERE_API_KEY: Optional[str] = None

    class Config:
        env_file = ".env"


settings = Settings()
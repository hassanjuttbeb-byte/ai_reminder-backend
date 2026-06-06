import os
from typing import Optional
# pyrefly: ignore [missing-import]
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    GROQ_API_KEY: Optional[str] = None
    DATABASE_URL: str = "sqlite:///./productivity_agent.db"
    
    # SMTP Email configuration
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    
    # Fallback/Default recipient email address
    DEFAULT_REMINDER_EMAIL: str = "reminder-recipient@example.com"
    
    # Timezone — Pakistan Standard Time (UTC+5)
    TIMEZONE: str = "Asia/Karachi"
    
    # Display name used when the agent sends emails
    AGENT_NAME: str = "AI Productivity Agent"
    
    # JWT secret key for authentication
    SECRET_KEY: Optional[str] = None
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

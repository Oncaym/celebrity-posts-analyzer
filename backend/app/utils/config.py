import os
from pathlib import Path
from dotenv import load_dotenv

# ✅ 强制加载 backend/.env 文件
load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")

from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Celebrity Posts Analyzer"
    DEBUG: bool = False
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Database
    DATABASE_URL: str = "sqlite:///./celebrity_analyzer.db"
    
    # Replicate - NOW OPTIONAL WITH DEFAULT
    REPLICATE_API_TOKEN: str = "dummy_token_for_testing"
    
    # Social Media APIs
    TWITTER_API_KEY: str = ""
    TWITTER_API_SECRET: str = ""
    TWITTER_ACCESS_TOKEN: str = ""
    TWITTER_ACCESS_SECRET: str = ""
    TWITTER_BEARER_TOKEN: str = ""
    
    # DigitalOcean Spaces
    DO_SPACES_KEY: str = ""
    DO_SPACES_SECRET: str = ""
    DO_SPACES_REGION: str = "nyc3"
    DO_SPACES_BUCKET: str = "celebrity-posts"
    DO_SPACES_ENDPOINT: str = "https://nyc3.digitaloceanspaces.com"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # Analysis Settings
    ANALYSIS_BATCH_SIZE: int = 200
    MAX_POSTS_PER_CELEBRITY: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

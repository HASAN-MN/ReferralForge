from __future__ import annotations
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Core Application ---
    ENV: str = "development"
    APP_NAME: str = "ReferralForge"
    DATABASE_URL: str = "sqlite+aiosqlite:///./referralforge.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    # --- LLM Routing (Free Tier) ---
    GROQ_API_KEY: str | None = None
    GEMINI_API_KEY: str | None = None
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    DEFAULT_LLM_PROVIDER: Literal["groq", "gemini", "ollama"] = "groq"
    SCORING_MODEL: str = "llama-3.3-70b-versatile"
    DRAFTING_MODEL: str = "llama-3.3-70b-versatile"

    # --- Job APIs ---
    ARBEITNOW_API_URL: str = "https://www.arbeitnow.com/api/job-board-api"
    REMOTIVE_API_URL: str = "https://remotive.com/api/remote-jobs"
    
    # API Keys for expanded sources (Adzuna, RapidAPI for StepStone, Wellfound)
    ADZUNA_APP_ID: str | None = None
    ADZUNA_APP_KEY: str | None = None
    RAPIDAPI_KEY: str | None = None
    WELLFOUND_API_KEY: str | None = None

    # --- Targeting (Updated to all of Germany) ---
    TARGET_LOCATION: str = "Germany (All Cities)"
    TARGET_MARKET: str = "DACH_EU"
    MIN_MATCH_SCORE: float = 0.65

    # --- Safety / GDPR / Rate Limits ---
    MAX_DAILY_EMAIL_SENDS: int = 30
    CRITIQUE_MAX_RETRIES: int = 1
    CONSENT_BASIS_DEFAULT: str = "legitimate_interest_prospecting"

    # --- Gmail OAuth ---
    GMAIL_CLIENT_ID: str | None = None
    GMAIL_CLIENT_SECRET: str | None = None
    GMAIL_REDIRECT_URI: str = "http://localhost:8000/api/v1/outreach/gmail/callback"
    GMAIL_TOKEN_PATH: str = "./gmail_token.json"

    # --- Observability ---
    SENTRY_DSN: str | None = None

settings = Settings()
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "AI Symptom Triage Assistant"
    app_version: str = "0.1.0"
    debug: bool = False

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ai_enabled: bool = False

    rules_dir: Path = Path(__file__).parent / "rules"
    prompts_dir: Path = Path(__file__).parent / "prompts"

    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_prefix = "TRIAGE_"


settings = Settings()

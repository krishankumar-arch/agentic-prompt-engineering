"""Settings from environment variables or the .env file."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    database_url: str
    provider: str
    ollama_url: str
    ollama_model: str
    aws_region: str
    bedrock_model_id: str
    max_model_calls: int


def load_settings() -> Settings:
    env = os.environ.get
    return Settings(
        database_url=env("DATABASE_URL", "postgresql://trips:local-only@localhost:5433/trips"),
        provider=env("MODEL_PROVIDER", "demo").lower(),
        ollama_url=env("OLLAMA_URL", "http://localhost:11434").rstrip("/"),
        ollama_model=env("OLLAMA_MODEL", "qwen3:8b"),
        aws_region=env("AWS_REGION", "us-east-1"),
        bedrock_model_id=env("BEDROCK_MODEL_ID", "global.anthropic.claude-sonnet-5-6"),
        max_model_calls=int(env("MAX_MODEL_CALLS", "40")),
    )

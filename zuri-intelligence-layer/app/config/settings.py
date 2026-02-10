from __future__ import annotations

"""
Central application settings.

All environment-driven configuration for the intelligence layer lives here so
that:
- production vs. sandbox vs. local can be switched without code changes
- LLM / Zuri / Redis credentials never leak into business logic
- safety thresholds are centrally controlled
"""

from functools import lru_cache
from typing import List, Optional

from pydantic import BaseSettings, AnyHttpUrl, Field, validator


class Settings(BaseSettings):
    # --- Core app ---
    app_name: str = "Zuri Intelligence Layer"
    environment: str = Field("local", regex="^(local|dev|staging|prod)$")
    debug: bool = False

    api_prefix: str = "/api"
    allowed_origins: List[AnyHttpUrl] = []

    # --- LLM configuration ---
    llm_provider: str = Field(
        "openai",
        description="Descriptive provider name, e.g. openai, azure, llama, etc.",
    )
    llm_base_url: Optional[AnyHttpUrl] = Field(
        None,
        description="Base URL for the LLM API. If None, the client will use the SDK default.",
    )
    llm_model: str = "gpt-4.1-mini"
    llm_api_key: Optional[str] = None
    llm_timeout_seconds: float = 10.0
    llm_max_retries: int = 2

    # Feature flags for LLM usage
    enable_llm_nlu: bool = False
    enable_llm_clarification: bool = False

    # --- State store / cache ---
    state_backend: str = Field(
        "memory", regex="^(memory|redis)$", description="Where to store conversation state."
    )
    redis_url: Optional[str] = None

    # --- Safety & guardrails ---
    min_intent_confidence: float = 0.6
    clarification_confidence_delta: float = 0.15
    max_turns_before_handoff: int = 10

    # --- Zuri backend configuration ---
    zuri_base_url: AnyHttpUrl | None = Field(
        None,
        description="Base URL for Zuri/Safaricom backend APIs, e.g. https://zuri.internal/api",
    )
    zuri_api_key: Optional[str] = Field(
        None,
        description="API key or token used to authenticate with Zuri backend.",
    )
    zuri_timeout_seconds: float = 5.0
    zuri_max_retries: int = 2

    # --- Logging / observability ---
    log_level: str = Field("INFO", regex="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    enable_request_logging: bool = True
    enable_trace_ids: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @validator("llm_max_retries", "zuri_max_retries")
    def _clamp_retries(cls, v: int) -> int:
        return max(0, min(v, 5))


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance to avoid re-parsing environment on every request.
    """

    return Settings()


settings = get_settings()


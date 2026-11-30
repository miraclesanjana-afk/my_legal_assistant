"""Configuration for my_legal_assitant. Secrets are never logged."""

from __future__ import annotations

import os
from dataclasses import dataclass

TRUTHY = {"1", "true", "yes", "y", "on"}


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in TRUTHY


def _int_env(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _float_env(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Config:
    agent_name: str = "my_legal_assitant"
    app_env: str = "development"
    llm_provider: str = ""
    llm_model: str = ""
    llm_base_url: str = ""
    llm_timeout: int = 60
    llm_max_tokens: int = 4096
    llm_temperature: float = 0.0
    enable_web_check: bool = False
    web_check_timeout: int = 15
    disable_content_logging: bool = True
    # API key is intentionally repr=False and omitted from safe_dict().
    llm_api_key: str = ""

    def __repr__(self) -> str:  # pragma: no cover - safety aid
        return (
            "Config("
            f"agent_name={self.agent_name!r}, app_env={self.app_env!r}, "
            f"llm_provider={self.llm_provider!r}, llm_model={self.llm_model!r}, "
            f"llm_base_url={self.llm_base_url!r}, llm_timeout={self.llm_timeout!r}, "
            f"llm_max_tokens={self.llm_max_tokens!r}, llm_temperature={self.llm_temperature!r}, "
            f"enable_web_check={self.enable_web_check!r}, web_check_timeout={self.web_check_timeout!r}, "
            f"disable_content_logging={self.disable_content_logging!r}, "
            "llm_api_key=<redacted>)"
        )

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            agent_name=os.environ.get("AGENT_NAME", "my_legal_assitant"),
            app_env=os.environ.get("APP_ENV", "development"),
            llm_provider=os.environ.get("LLM_PROVIDER", ""),
            llm_model=os.environ.get("LLM_MODEL", ""),
            llm_api_key=os.environ.get("LLM_API_KEY", ""),
            llm_base_url=os.environ.get("LLM_BASE_URL", ""),
            llm_timeout=_int_env("LLM_TIMEOUT", 60),
            llm_max_tokens=_int_env("LLM_MAX_TOKENS", 4096),
            llm_temperature=_float_env("LLM_TEMPERATURE", 0.0),
            enable_web_check=_bool_env("ENABLE_WEB_CHECK", False),
            web_check_timeout=_int_env("WEB_CHECK_TIMEOUT", 15),
            disable_content_logging=_bool_env("DISABLE_CONTENT_LOGGING", True),
        )

    def safe_dict(self) -> dict[str, object]:
        """Return configuration safe to print. Never includes llm_api_key."""
        return {
            "agent_name": self.agent_name,
            "app_env": self.app_env,
            "llm_provider": self.llm_provider,
            "llm_model": self.llm_model,
            "llm_base_url_configured": bool(self.llm_base_url),
            "llm_api_key_configured": bool(self.llm_api_key),
            "llm_timeout": self.llm_timeout,
            "llm_max_tokens": self.llm_max_tokens,
            "llm_temperature": self.llm_temperature,
            "enable_web_check": self.enable_web_check,
            "web_check_timeout": self.web_check_timeout,
            "disable_content_logging": self.disable_content_logging,
        }

"""Provider-neutral LLM client. No model/provider identity is hardcoded."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Protocol
from urllib import error, request

from .config import Config


class LLMError(RuntimeError):
    """Raised when the chat-completions call fails. Never includes secrets."""


class LLMClient(Protocol):
    def complete(self, *, system: str, user: str, temperature: float | None = None) -> str:
        """Return assistant content. Implementations must not log secrets or user case details."""
        ...


@dataclass(frozen=True)
class FakeLLM:
    """Offline test client. Returns valid JSON matching LegalAnswer."""

    response: str | None = None

    def complete(self, *, system: str, user: str, temperature: float | None = None) -> str:
        if self.response is not None:
            return self.response
        return json.dumps(
            {
                "answer": (
                    "Offline test answer. No model call was made. "
                    "Verify current statutory text at https://www.indiacode.nic.in."
                ),
                "citations": [],
                "suggested_next_steps": ["Switch to a real LLM provider for full answers."],
                "deadlines": [],
                "emergency_guidance": None,
                "safety_note": "Legal information, not legal advice.",
            }
        )


@dataclass(frozen=True)
class OpenAICompatibleLLM:
    """Minimal OpenAI-compatible chat-completions client using only the stdlib.

    Requires LLM_BASE_URL, LLM_MODEL, and LLM_API_KEY at runtime. No key is stored in source.
    """

    base_url: str
    model: str
    api_key: str
    timeout: int = 60
    max_tokens: int = 4096

    def __repr__(self) -> str:  # pragma: no cover - safety aid
        return (
            "OpenAICompatibleLLM("
            f"base_url={self.base_url!r}, model={self.model!r}, "
            "api_key=<redacted>, "
            f"timeout={self.timeout!r}, max_tokens={self.max_tokens!r})"
        )

    @classmethod
    def from_config(cls, config: Config) -> "OpenAICompatibleLLM":
        missing = [
            name
            for name, value in {
                "LLM_BASE_URL": config.llm_base_url,
                "LLM_MODEL": config.llm_model,
                "LLM_API_KEY": config.llm_api_key,
            }.items()
            if not value
        ]
        if missing:
            raise LLMError(
                "Missing required runtime settings: "
                + ", ".join(missing)
                + ". Set env vars or use --offline for tests. No secrets are read from repo files."
            )
        return cls(
            base_url=config.llm_base_url,
            model=config.llm_model,
            api_key=config.llm_api_key,
            timeout=config.llm_timeout,
            max_tokens=config.llm_max_tokens,
        )

    @property
    def endpoint(self) -> str:
        base = self.base_url.rstrip("/")
        if base.endswith("/chat/completions"):
            return base
        return base + "/chat/completions"

    def complete(self, *, system: str, user: str, temperature: float | None = None) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0 if temperature is None else temperature,
            "max_tokens": self.max_tokens,
        }
        body = json.dumps(payload).encode("utf-8")
        req = request.Request(
            self.endpoint,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + self.api_key,
            },
        )
        try:
            with request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310 - runtime URL from env
                raw = resp.read().decode("utf-8")
        except error.HTTPError as exc:
            raise LLMError(f"LLM HTTP error: {exc.code}. Check provider settings; secrets are redacted.") from None
        except error.URLError as exc:
            raise LLMError("LLM request failed due to network/URL error; secrets are redacted.") from None
        except TimeoutError:
            raise LLMError("LLM request timed out; secrets are redacted.") from None

        try:
            data = json.loads(raw)
            content = data["choices"][0]["message"]["content"]
        except (json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            raise LLMError("LLM returned an unexpected response shape.") from exc
        if not isinstance(content, str):
            raise LLMError("LLM returned non-string content.")
        return content


def build_llm(config: Config, *, offline: bool = False) -> LLMClient:
    if offline:
        return FakeLLM()
    return OpenAICompatibleLLM.from_config(config)

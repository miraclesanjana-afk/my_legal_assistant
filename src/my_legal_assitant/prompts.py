"""Load packaged system prompt."""

from __future__ import annotations

from importlib import resources

PROMPT_RESOURCE = "prompts/my_legal_assitant.md"
AGENT_NAME = "my_legal_assitant"


def load_system_prompt() -> str:
    """Read packaged my_legal_assitant system prompt. No user data is inserted here."""
    root = resources.files("my_legal_assitant")
    return (root / PROMPT_RESOURCE).read_text(encoding="utf-8")

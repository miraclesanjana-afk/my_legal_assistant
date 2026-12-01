"""Google ADK (Vertex AI Agent Engine) agent for my_legal_assitant.

Read-only Indian women's and children's justice legal-information agent.
Not legal advice. Reuses the existing my_legal_assitant library for the
packaged system prompt, safety/emergency handling, schemas, and lenient
JSON parsing, so behavior matches the standalone CLI agent.

No model/provider identity is hardcoded in output. No secrets are read
from this file; configure via environment variables (see .env.example).

Local run:    adk run my_legal_assistant_adk
Web UI:       adk web
Deploy:       adk deploy agent_engine my_legal_assistant_adk \
                  --project=PROJECT --region=REGION \
                  --extra_packages=REPO_ROOT
"""

from __future__ import annotations

import json
import os

from google.adk.agents import Agent, Context
from google.adk.apps import App
from google.adk.models.llm_response import LlmResponse
from google.genai import types

from my_legal_assitant.agent import OUTPUT_INSTRUCTION, parse_answer
from my_legal_assitant.prompts import AGENT_NAME, load_system_prompt
from my_legal_assitant.safety import emergency_guidance_for, with_safety_note
from my_legal_assitant.schemas import DISCLAIMER

APP_NAME = "my_legal_assistant_adk"

# ADK built-in default is gemini-3.5-flash; allow env override for your project's
# available Gemini models. No provider key/model is hardcoded in output.
DEFAULT_MODEL = "gemini-3.5-flash"

DEFAULT_MAX_OUTPUT_TOKENS = 4096

SYSTEM_INSTRUCTION = (
    load_system_prompt().rstrip()
    + "\n\n"
    + OUTPUT_INSTRUCTION
    + "\nReturn a single JSON object only; no markdown fences, no extra prose."
)


def _model_name() -> str:
    return os.environ.get("ADK_MODEL") or DEFAULT_MODEL


def _max_output_tokens() -> int:
    raw = os.environ.get("ADK_MAX_OUTPUT_TOKENS")
    try:
        return int(raw) if raw else DEFAULT_MAX_OUTPUT_TOKENS
    except ValueError:
        return DEFAULT_MAX_OUTPUT_TOKENS


def _user_text(callback_context: Context) -> str:
    """Best-effort extraction of the user's message for safety scanning."""
    try:
        content = callback_context.user_content
    except AttributeError:
        return ""
    if not content or not getattr(content, "parts", None):
        return ""
    return "\n".join(
        part.text for part in content.parts if getattr(part, "text", None)
    )


def _response_text(llm_response: LlmResponse) -> str:
    content = llm_response.content
    if not content or not getattr(content, "parts", None):
        return ""
    return "".join(part.text for part in content.parts if getattr(part, "text", None))


def apply_legal_answer_policy(
    callback_context: Context,
    llm_response: LlmResponse,
) -> LlmResponse | None:
    """Post-process model output with my_legal_assitant parsing + safety rules.

    Mirrors my_legal_assitant.agent.MyLegalAssitant.answer:
    - parse leniently, never invent citations on failure;
    - add emergency guidance + no-blame safety note when risk is detected;
    - always keep the legal disclaimer.
    """
    if llm_response.partial:
        return None
    if llm_response.error_code:
        return None
    if not llm_response.content or not getattr(llm_response.content, "parts", None):
        return None

    raw = _response_text(llm_response)
    if not raw.strip():
        return None

    question = _user_text(callback_context)
    parsed = parse_answer(raw)

    emergency = emergency_guidance_for(question)
    if emergency:
        # Keep model-provided emergency_guidance if present; always ensure safety note.
        parsed.emergency_guidance = (
            emergency if not parsed.emergency_guidance else parsed.emergency_guidance
        )
        parsed.safety_note = with_safety_note(question)
    if not parsed.disclaimer:
        parsed.disclaimer = DISCLAIMER

    llm_response.content = types.Content(
        role="model",
        parts=[types.Part(text=json.dumps(parsed.to_dict()))],
    )
    return llm_response


root_agent = Agent(
    name=AGENT_NAME,
    model=_model_name(),
    description=(
        "Read-only Indian women's and children's justice legal-information agent. "
        "Not legal advice. Cites statutory clauses; verify at indiacode.nic.in."
    ),
    instruction=SYSTEM_INSTRUCTION,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.0,
        max_output_tokens=_max_output_tokens(),
    ),
    after_model_callback=apply_legal_answer_policy,
)

# Agent Engine app object (also used by `adk web` / `adk run` when present).
app = App(name=APP_NAME, root_agent=root_agent)

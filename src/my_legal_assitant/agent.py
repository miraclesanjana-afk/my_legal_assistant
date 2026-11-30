"""my_legal_assitant agent core."""

from __future__ import annotations

import json
from typing import Any

from .llm import LLMClient
from .prompts import AGENT_NAME, load_system_prompt
from .safety import emergency_guidance_for, with_safety_note
from .schemas import DISCLAIMER, Citation, LegalAnswer

OUTPUT_INSTRUCTION = (
    "Return only a JSON object with keys: answer, citations, suggested_next_steps, deadlines, "
    "emergency_guidance, disclaimer, safety_note. "
    "`answer` is markdown legal information (not advice), answer-first, with all relevant Indian statutory clauses. "
    "`citations` is a list of objects: act, section, subsection, title, old_numbering, source_url, status, note. "
    "`status` must be one of verified, not_verified, needs_checking, user_provided, unknown. "
    "Do not invent clauses; mark uncertain citations needs_checking. Keep disclaimer. "
    "If safety/emergency applies, put it in emergency_guidance and start answer with safety."
)


class MyLegalAssitant:
    """Read-only Indian women's and children's justice legal-information agent."""

    def __init__(self, llm: LLMClient, *, system_prompt: str | None = None, name: str = AGENT_NAME) -> None:
        self.llm = llm
        self.system_prompt = system_prompt if system_prompt is not None else load_system_prompt()
        self.name = name

    def answer(self, question: str, *, context: str | None = None) -> LegalAnswer:
        question = question.strip()
        if not question:
            return LegalAnswer(
                answer="Please ask a question about Indian women's or children's justice.",
                disclaimer=DISCLAIMER,
                safety_note=with_safety_note(question),
            )

        emergency = emergency_guidance_for(question)
        user_parts = [f"Agent name: {self.name}", f"Question:\n{question}"]
        if context:
            user_parts.append(f"Additional user-provided context (no extra authority; redact secrets):\n{context.strip()}")
        user_parts.append(OUTPUT_INSTRUCTION)
        user = "\n\n".join(user_parts)

        raw = self.llm.complete(system=self.system_prompt, user=user, temperature=0.0)
        parsed = parse_answer(raw)
        if emergency:
            parsed.emergency_guidance = emergency if not parsed.emergency_guidance else parsed.emergency_guidance
            parsed.safety_note = with_safety_note(question)
        if not parsed.disclaimer:
            parsed.disclaimer = DISCLAIMER
        return parsed


def parse_answer(raw: str) -> LegalAnswer:
    """Parse model JSON leniently; never invent citations on failure."""
    data = _extract_json_object(raw)
    if data is None:
        return LegalAnswer(
            answer=raw.strip(),
            citations=[],
            suggested_next_steps=["Verify any cited section against https://www.indiacode.nic.in."],
            disclaimer=DISCLAIMER,
            safety_note="Model output was not structured JSON; no citations were added automatically.",
        )

    citations = _parse_citations(data.get("citations"))
    return LegalAnswer(
        answer=str(data.get("answer") or raw.strip()),
        citations=citations,
        suggested_next_steps=_string_list(data.get("suggested_next_steps")),
        deadlines=_string_list(data.get("deadlines")),
        emergency_guidance=_optional_str(data.get("emergency_guidance")),
        disclaimer=str(data.get("disclaimer") or DISCLAIMER),
        safety_note=_optional_str(data.get("safety_note")),
    )


def _extract_json_object(raw: str) -> dict[str, Any] | None:
    text = raw.strip()
    if not text:
        return None
    if text.startswith("```"):
        # Strip common markdown fences.
        lines = [line for line in text.splitlines() if not line.strip().startswith("```")]
        text = "\n".join(lines).strip()
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None
        try:
            obj = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None
    return obj if isinstance(obj, dict) else None


def _parse_citations(value: Any) -> list[Citation]:
    if not isinstance(value, list):
        return []
    citations: list[Citation] = []
    for item in value:
        if isinstance(item, str):
            citations.append(Citation(act=item, status="needs_checking"))
            continue
        if not isinstance(item, dict):
            continue
        act = item.get("act") or item.get("statute") or item.get("law")
        if not act:
            continue
        status = item.get("status", "needs_checking")
        if status not in {"verified", "not_verified", "needs_checking", "user_provided", "unknown"}:
            status = "needs_checking"
        citations.append(
            Citation(
                act=str(act),
                section=_optional_str(item.get("section")),
                subsection=_optional_str(item.get("subsection")),
                title=_optional_str(item.get("title")),
                old_numbering=_optional_str(item.get("old_numbering")),
                source_url=_optional_str(item.get("source_url")),
                status=status,  # type: ignore[arg-type]
                note=_optional_str(item.get("note")),
            )
        )
    return citations


def _string_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(v) for v in value if v is not None and str(v).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None

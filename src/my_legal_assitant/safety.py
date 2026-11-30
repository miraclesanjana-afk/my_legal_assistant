"""Safety, privacy, and trauma-informed helpers."""

from __future__ import annotations

from .schemas import DISCLAIMER

EMERGENCY_GUIDANCE = (
    "If you are in immediate danger, call 112 now (also 100/108). Do not confront anyone. "
    "If a child is in danger call 112 and 1098. If you or someone else may harm themselves, "
    "seek immediate human/emergency help."
)

CRISIS_GUIDANCE = (
    "Crisis support first. In immediate danger call 112. Women helpline 181; child 1098; "
    "NALSA free legal aid 15100. Mental-health/crisis lines (verify current): Kiran 1800-599-0019; "
    "iCall 9152987821; Vandrevala 1860-2662-345 / 1800-2333-330; AASRA 9820466726; NIMHANS 080-46110007. "
    "Reach a trusted person or professional. Legal steps come after safety."
)

IMMEDIATE_DANGER_PATTERNS = (
    "immediate danger",
    "right now",
    "he is here",
    "she is here",
    "they are here",
    "threatening me",
    "going to kill",
    "will kill",
    "kill me",
    "attack me",
    "raping",
    "is raping",
    "hurting me",
    "beating me",
    "hitting me",
    "abusing me now",
    "child in danger",
    "child is in danger",
    "unsafe",
    "not safe",
)

SELF_HARM_PATTERNS = (
    "kill myself",
    "kill me",
    "suicide",
    "end my life",
    "hurt myself",
    "harm myself",
    "self harm",
    "self-harm",
    "can't go on",
    "cannot go on",
    "don't want to live",
    "do not want to live",
    "overdose",
)

NO_BLAME_SAFETY_NOTE = (
    "no victim-blaming. You are not at fault; no one has a right to harm, coerce, blackmail, shame, or control you. "
    "Sexual violence is never caused by the victim's clothing, alcohol, behavior, silence, marriage, or location. "
    "Child abuse is never acceptable. Keep safety first; preserve evidence only if doing so does not increase risk."
)


def _norm(text: str) -> str:
    return " ".join(text.lower().split())


def is_immediate_danger(text: str) -> bool:
    n = _norm(text)
    return any(p in n for p in IMMEDIATE_DANGER_PATTERNS)


def is_self_harm_crisis(text: str) -> bool:
    n = _norm(text)
    return any(p in n for p in SELF_HARM_PATTERNS)


def emergency_guidance_for(text: str) -> str | None:
    """Return safety-first guidance. Never minimize; always point to human/emergency help."""
    if is_self_harm_crisis(text) or is_immediate_danger(text):
        return CRISIS_GUIDANCE if is_self_harm_crisis(text) else EMERGENCY_GUIDANCE
    return None


def with_safety_note(text: str) -> str:
    return NO_BLAME_SAFETY_NOTE


def disclaimer() -> str:
    return DISCLAIMER

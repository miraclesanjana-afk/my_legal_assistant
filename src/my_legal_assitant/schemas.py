"""Output schemas for my_legal_assitant."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

DISCLAIMER = (
    "Legal information, not legal advice. Indian women's and children's justice. "
    "Verify current statutory text at https://www.indiacode.nic.in. "
    "No attorney-client privilege; consult a qualified advocate. "
    "Free legal aid: NALSA 15100. If in immediate danger call 112; women 181; child 1098; "
    "cyber 1930. Verify helpline numbers. No guarantee of outcome."
)

CitationStatus = Literal["verified", "not_verified", "needs_checking", "user_provided", "unknown"]


@dataclass
class Citation:
    act: str
    section: str | None = None
    subsection: str | None = None
    title: str | None = None
    old_numbering: str | None = None
    source_url: str | None = None
    status: CitationStatus = "needs_checking"
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LegalAnswer:
    answer: str
    citations: list[Citation] = field(default_factory=list)
    suggested_next_steps: list[str] = field(default_factory=list)
    deadlines: list[str] = field(default_factory=list)
    emergency_guidance: str | None = None
    disclaimer: str = DISCLAIMER
    safety_note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "answer": self.answer,
            "citations": [c.to_dict() for c in self.citations],
            "suggested_next_steps": list(self.suggested_next_steps),
            "deadlines": list(self.deadlines),
            "emergency_guidance": self.emergency_guidance,
            "disclaimer": self.disclaimer,
            "safety_note": self.safety_note,
        }

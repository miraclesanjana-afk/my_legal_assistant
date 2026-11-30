"""Optional read-only FastAPI service for my_legal_assitant."""

from __future__ import annotations

from typing import Any

from .agent import MyLegalAssitant
from .config import Config
from .llm import LLMError, build_llm
from .prompts import AGENT_NAME


def create_app() -> Any:
    try:
        from fastapi import FastAPI, HTTPException
        from pydantic import BaseModel, Field
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("Install server extras: pip install '.[server]'") from exc

    class AskRequest(BaseModel):
        question: str = Field(min_length=1, max_length=20000)
        context: str | None = Field(default=None, max_length=40000)

    app = FastAPI(
        title="my_legal_assitant",
        description="Indian women's and children's justice legal-information. Not legal advice.",
        version="0.1.0",
    )

    @app.get("/health")
    def health() -> dict[str, object]:
        return {"ok": True, "agent": AGENT_NAME}

    @app.get("/agent")
    def agent_info() -> dict[str, object]:
        return {
            "name": AGENT_NAME,
            "scope": "Indian women's and children's justice; rape; sexual harassment; domestic violence; child abuse; POCSO; legal steps; clauses",
            "read_only": True,
            "legal_advice": False,
            "stores_case_data": False,
        }

    @app.post("/ask")
    def ask(payload: AskRequest) -> dict[str, object]:
        config = Config.from_env()
        try:
            llm = build_llm(config, offline=False)
        except LLMError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from None
        answer = MyLegalAssitant(llm, name=config.agent_name).answer(payload.question, context=payload.context)
        return answer.to_dict()

    return app

"""CLI for my_legal_assitant."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from . import __version__
from .agent import MyLegalAssitant
from .config import Config
from .knowledge import CLAUSE_INDEX, list_scopes, search_clauses
from .llm import LLMError, build_llm
from .safety import CRISIS_GUIDANCE, EMERGENCY_GUIDANCE, disclaimer
from .schemas import LegalAnswer

PROG = "my_legal_assitant"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROG,
        description=(
            "my_legal_assitant — Indian women's and children's justice legal-information agent. "
            "Not legal advice. Cites relevant Indian clauses and suggests safe legal steps."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    ask = sub.add_parser("ask", help="Ask one question.")
    ask.add_argument("question", help="Question about Indian women's/children's justice.")
    ask.add_argument("--context", help="Additional user-provided context. Redact secrets; no PII needed.")
    ask.add_argument("--offline", action="store_true", help="Use offline FakeLLM for testing; no provider call.")
    ask.add_argument("--json", action="store_true", help="Print full JSON LegalAnswer.")
    ask.add_argument("--no-web-check", action="store_true", help="Disable optional web check.")

    chat = sub.add_parser("chat", help="Interactive chat; nothing is persisted.")
    chat.add_argument("--offline", action="store_true", help="Use offline FakeLLM for testing.")

    clauses = sub.add_parser("clauses", help="Print condensed statutory clause index.")
    clauses.add_argument("topic", nargs="?", default="", help="Filter by scope/act/keyword.")
    clauses.add_argument("--json", action="store_true", help="Print JSON.")

    serve = sub.add_parser("serve", help="Run optional FastAPI service (requires .[server]).")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)

    sub.add_parser("doctor", help="Print safe config/status; never prints secrets.")
    sub.add_parser("disclaimer", help="Print legal-information disclaimer.")
    sub.add_parser("safety", help="Print emergency/crisis guidance.")
    return parser


COMMANDS = {"ask", "chat", "clauses", "serve", "doctor", "disclaimer", "safety"}


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    raw_args = list(argv) if argv is not None else sys.argv[1:]
    # Convenience: `my_legal_assitant "question"` == `my_legal_assitant ask "question"`.
    if raw_args and raw_args[0] not in COMMANDS and not raw_args[0].startswith("-"):
        raw_args = ["ask", raw_args[0], *raw_args[1:]]
    args = parser.parse_args(raw_args)
    command = args.command or "ask"

    if command == "doctor":
        config = Config.from_env()
        print(json.dumps(config.safe_dict(), indent=2))
        print(json.dumps({"agent_name": config.agent_name, "prompt_packaged": True, "version": __version__}, indent=2))
        return 0

    if command == "disclaimer":
        print(disclaimer())
        return 0

    if command == "safety":
        print(EMERGENCY_GUIDANCE)
        print()
        print(CRISIS_GUIDANCE)
        return 0

    if command == "clauses":
        entries = search_clauses(getattr(args, "topic", ""))
        if getattr(args, "json", False):
            print(json.dumps([e.__dict__ for e in entries], indent=2))
        else:
            if not entries:
                print("No matching clauses. Available scopes:", ", ".join(list_scopes()))
            for e in entries:
                print(f"[{e.scope}] {e.act}")
                print(f"  Sections: {e.sections}")
                print(f"  Notes: {e.notes}")
                print(f"  Source: {e.source_url}")
        return 0

    if command == "serve":
        return serve(host=args.host, port=args.port)

    if command == "chat":
        return chat(offline=getattr(args, "offline", False))

    question = getattr(args, "question", None)
    if question is None:
        parser.print_help()
        return 2
    return ask(
        question=question,
        context=getattr(args, "context", None),
        offline=getattr(args, "offline", False),
        json_output=getattr(args, "json", False),
        no_web_check=getattr(args, "no_web_check", False),
    )


def _agent(config: Config, *, offline: bool) -> MyLegalAssitant:
    llm = build_llm(config, offline=offline)
    return MyLegalAssitant(llm, name=config.agent_name)


def ask(*, question: str, context: str | None, offline: bool, json_output: bool, no_web_check: bool) -> int:
    config = Config.from_env()
    if no_web_check:
        config = replace_config(config, enable_web_check=False)
    try:
        answer = _agent(config, offline=offline).answer(question, context=context)
    except LLMError as exc:
        print(f"my_legal_assitant: {exc}", file=sys.stderr)
        return 2
    print_answer(answer, json_output=json_output)
    return 0


def chat(*, offline: bool) -> int:
    config = Config.from_env()
    try:
        agent = _agent(config, offline=offline)
    except LLMError as exc:
        print(f"my_legal_assitant: {exc}", file=sys.stderr)
        return 2
    print("my_legal_assitant ready. Nothing is persisted. Ctrl+C or Ctrl+D to exit. Safety first; not legal advice.")
    while True:
        try:
            question = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not question:
            continue
        if question.lower() in {"exit", "quit", "q"}:
            return 0
        try:
            answer = agent.answer(question)
        except LLMError as exc:
            print(f"my_legal_assitant: {exc}", file=sys.stderr)
            continue
        print_answer(answer, json_output=False)


def print_answer(answer: LegalAnswer, *, json_output: bool) -> None:
    if json_output:
        print(json.dumps(answer.to_dict(), indent=2, ensure_ascii=False))
        return
    if answer.emergency_guidance:
        print(answer.emergency_guidance)
        print()
    print(answer.answer.strip())
    if answer.deadlines:
        print("\nDeadlines / time limits (verify current law):")
        for item in answer.deadlines:
            print(f"- {item}")
    if answer.suggested_next_steps:
        print("\nSuggested next steps:")
        for item in answer.suggested_next_steps:
            print(f"- {item}")
    if answer.citations:
        print("\nCitations (verify current text at https://www.indiacode.nic.in):")
        for c in answer.citations:
            sec = f" §{c.section}" if c.section else ""
            sub = f"({c.subsection})" if c.subsection else ""
            old = f"; formerly {c.old_numbering}" if c.old_numbering else ""
            title = f" — {c.title}" if c.title else ""
            print(f"- {c.act}{sec}{sub}{old}{title} [{c.status}]" + (f" — {c.note}" if c.note else ""))
    if answer.safety_note:
        print("\nSafety note:\n" + answer.safety_note)
    print("\n" + answer.disclaimer)


def replace_config(config: Config, **changes: object) -> Config:
    data = {
        "agent_name": config.agent_name,
        "app_env": config.app_env,
        "llm_provider": config.llm_provider,
        "llm_model": config.llm_model,
        "llm_api_key": config.llm_api_key,
        "llm_base_url": config.llm_base_url,
        "llm_timeout": config.llm_timeout,
        "llm_max_tokens": config.llm_max_tokens,
        "llm_temperature": config.llm_temperature,
        "enable_web_check": config.enable_web_check,
        "web_check_timeout": config.web_check_timeout,
        "disable_content_logging": config.disable_content_logging,
    }
    data.update(changes)
    return Config(**data)  # type: ignore[arg-type]


def serve(*, host: str, port: int) -> int:
    try:
        import uvicorn  # type: ignore[import-not-found]
    except ImportError:
        print("Install server extras: pip install '.[server]'", file=sys.stderr)
        return 2
    from .server import create_app

    uvicorn.run(create_app(), host=host, port=port, log_level="info")
    return 0


# expose for tests
__all__ = ["main", "build_parser", "CLAUSE_INDEX"]

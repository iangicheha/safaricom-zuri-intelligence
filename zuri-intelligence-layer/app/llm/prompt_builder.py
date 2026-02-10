from __future__ import annotations

"""
Prompt construction utilities.

Prompts are built from static templates in data/prompts so that they can be
iterated on without touching code.
"""

from pathlib import Path
from typing import Dict


_PROMPTS_DIR = Path(__file__).resolve().parents[2] / "data" / "prompts"


def load_prompt(name: str) -> str:
    path = _PROMPTS_DIR / f"{name}.txt"
    if not path.exists():
        raise FileNotFoundError(f"Prompt not found: {path}")
    return path.read_text(encoding="utf-8")


def build_intent_extraction_prompt(user_text: str, locale: str = "en-KE") -> str:
    base = load_prompt("intent_extraction")
    return base.format(user_text=user_text, locale=locale)


def build_clarification_prompt(
    *, user_text: str, missing_slot: str, intent_name: str
) -> str:
    base = load_prompt("clarification")
    return base.format(
        user_text=user_text,
        missing_slot=missing_slot,
        intent_name=intent_name,
    )


def build_system_prompt(context: Dict[str, str]) -> str:
    base = load_prompt("system")
    return base.format(**context)


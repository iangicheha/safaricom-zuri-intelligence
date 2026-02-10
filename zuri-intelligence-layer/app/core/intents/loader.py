# it loads intents definations from JSON -> validate them using schemas.py -> return a clean IntentCatalog.
"""
Loads multiple json files
suppors:
- One intent per file
-list of intents per file
"""

import json
from pathlib import Path
from typing import Dict

from app.core.intents.schemas import IntentSchema, IntentCatalog


INTENTS_DIR = Path(__file__).parent / "definitions"


class IntentLoadError(Exception):
    """Raised when intent definitions are invalid."""


def load_intent_definitions() -> IntentCatalog:
    """
    Loads and validates all intent definitions from JSON files.
    """
    intents: Dict[str, IntentSchema] = {}

    if not INTENTS_DIR.exists():
        raise IntentLoadError(f"Intent definitions directory not found: {INTENTS_DIR}")

    for file_path in INTENTS_DIR.glob("*.json"):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise IntentLoadError(f"Invalid JSON in {file_path.name}: {e}")

        # Support single intent or list of intents per file
        records = data if isinstance(data, list) else [data]

        for record in records:
            try:
                intent = IntentSchema(**record)
            except Exception as e:
                raise IntentLoadError(
                    f"Invalid intent schema in {file_path.name}: {e}"
                )

            if intent.name in intents:
                raise IntentLoadError(
                    f"Duplicate intent name detected: {intent.name}"
                )

            intents[intent.name] = intent

    if not intents:
        raise IntentLoadError("No intent definitions found")

    return IntentCatalog(intents=intents)

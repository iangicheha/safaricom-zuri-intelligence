from __future__ import annotations

"""
Helpers for turning LLM JSON/text into safe Python structures.
"""

import json
from typing import Any, Dict

from app.llm.validators import validate_structured_response


def parse_structured_response(raw: str) -> Dict[str, Any]:
    """
    Parse a JSON response from the LLM and validate its shape.
    """

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:  # noqa: BLE001
        raise ValueError(f"Invalid JSON from LLM: {exc}") from exc

    validate_structured_response(data)
    return data


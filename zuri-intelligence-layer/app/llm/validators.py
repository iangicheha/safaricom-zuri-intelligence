from __future__ import annotations

"""
Schema-level validation of LLM responses.

We keep this deliberately strict so that malformed responses are rejected
before they can impact downstream systems.
"""

from typing import Any, Dict


def validate_structured_response(data: Dict[str, Any]) -> None:
    """
    Expect a minimal structure like:
    {
      "intent": "buy_airtime",
      "slots": {...}
    }
    """

    if not isinstance(data, dict):
        raise ValueError("LLM response must be a JSON object")

    if "intent" in data and not isinstance(data["intent"], str):
        raise ValueError("LLM 'intent' field must be a string when present")

    slots = data.get("slots", {})
    if not isinstance(slots, dict):
        raise ValueError("LLM 'slots' field must be an object when present")


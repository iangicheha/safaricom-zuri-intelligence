from __future__ import annotations

"""
Response formatting helpers.

Keep all human-facing strings here so that:
- tone can be tuned centrally
- translations can be added later
"""

from typing import Optional


def format_clarification(missing_slot: Optional[str]) -> str:
    if missing_slot == "amount":
        return "How much would you like to spend?"
    if missing_slot == "payment_method":
        return "Which payment method would you like to use?"
    return "Please provide the missing information so I can continue."


def format_confirmation(message: str) -> str:
    """
    Wrap domain-specific confirmation messages in a consistent style.
    """

    return f"{message} Reply YES to confirm or NO to cancel."


def format_handoff_message(locale: str = "en-KE") -> str:
    if locale.startswith("sw"):
        return "Ninakuelekeza kwa mtoa huduma wa Safaricom. Tafadhali subiri..."
    return "Let me connect you to a Safaricom agent for further assistance."


def format_system_error(locale: str = "en-KE") -> str:
    if locale.startswith("sw"):
        return "Samahani, kuna hitilafu ya mfumo. Tafadhali jaribu tena baadaye."
    return "Sorry, something went wrong on our side. Please try again shortly."


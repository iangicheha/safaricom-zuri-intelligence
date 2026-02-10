#conversation handler it ask the right clarification question, confirms details if needed, hand off to ation execution. it does not decide intent ,validate schema, call llm .

# app/intents/buy_airtime.py

from typing import Dict, Optional

from app.responses.templates import ask_for_amount
from app.responses.formatter import format_confirmation


class BuyAirtimeHandler:
    intent_name = "buy_airtime"

    def clarify(self, missing_slot: str) -> str:
        """
        Ask for missing required information.
        """
        if missing_slot == "amount":
            return ask_for_amount()

        # Fallback clarification (should rarely happen)
        return "Please provide the required information to continue."

    def confirm(self, entities: Dict[str, any]) -> Optional[str]:
        """
        Optional confirmation before execution.
        For MVP, we keep this minimal.
        """
        amount = entities.get("amount")
        phone = entities.get("phone_number")

        if phone:
            return format_confirmation(
                f"Buy airtime worth KES {amount} for {phone}?"
            )

        return None

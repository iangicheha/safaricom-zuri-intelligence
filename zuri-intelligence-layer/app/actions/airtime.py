# app/actions/airtime.py

from typing import Dict

from app.actions.base import ActionResult


def buy_airtime(entities: Dict[str, any]) -> ActionResult:
    """
    Executes airtime purchase.
    Assumes entities are already validated.
    """

    amount = entities["amount"]
    phone = entities.get("phone_number", "self")

    # ---- MVP MOCK EXECUTION ----
    # Replace this with Zuri / Safaricom API call later
    transaction_id = "TXN123456789"

    # Simulated success response
    return ActionResult(
        success=True,
        message=f"Airtime purchase successful. KES {amount} sent to {phone}.",
        metadata={
            "transaction_id": transaction_id,
            "amount": amount,
            "phone": phone,
        }
    )

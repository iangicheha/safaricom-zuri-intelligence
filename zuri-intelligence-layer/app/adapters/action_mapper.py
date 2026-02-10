from __future__ import annotations

"""
Map high-level intents to concrete Zuri actions.

This is the only layer allowed to call `ZuriClient` directly. It converts
domain entities (amount, phone_number, etc.) into the payloads that Zuri
expects.
"""

from typing import Any, Dict

from app.actions.base import ActionResult
from app.adapters.zuri_client import ZuriClient
from app.state.models import ConversationState


class ActionMapper:
    def __init__(self) -> None:
        self._client = ZuriClient()

    async def execute(
        self,
        intent_name: str,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        """
        Translate an intent into a Zuri backend action.

        For now we implement a minimal mapping; this can be expanded intent by
        intent without touching the dialogue or NLU layers.
        """

        if intent_name == "buy_airtime":
            return await self._buy_airtime(entities, state, metadata)
        if intent_name == "buy_data":
            return await self._buy_data(entities, state, metadata)
        if intent_name == "check_balance":
            return await self._check_balance(entities, state, metadata)
        if intent_name == "activate_mpesa":
            return await self._activate_mpesa(entities, state, metadata)
        if intent_name == "mpesa_reversal":
            return await self._mpesa_reversal(entities, state, metadata)
        if intent_name == "mpesa_statement":
            return await self._mpesa_statement(entities, state, metadata)
        if intent_name == "mpesa_pin_help":
            return await self._mpesa_pin_help(entities, state, metadata)
        if intent_name == "get_puk":
            return await self._get_puk(entities, state, metadata)

        # Safe default – echo back intent and entities
        payload = {
            "intent": intent_name,
            "entities": entities,
            "metadata": metadata,
            "session_id": state.session_id,
        }
        # No dedicated endpoint – this will either be mocked locally or wired
        # to a generic "intent logging" endpoint in your backend.
        await self._client.check_balance(payload)
        return ActionResult(
            success=True,
            message="Got it. I'm processing your request.",
            metadata=payload,
        )

    async def _buy_airtime(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        amount = entities.get("amount")
        phone = entities.get("phone_number") or metadata.get("msisdn")

        payload = {
            "amount": amount,
            "phone_number": phone,
            "session_id": state.session_id,
        }

        await self._client.buy_airtime(payload)

        return ActionResult(
            success=True,
            message=f"Buying KES {amount} airtime for {phone}. You will receive a confirmation SMS shortly.",
            metadata=payload,
        )

    async def _buy_data(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        bundle = entities.get("bundle_size")
        amount = entities.get("amount")
        phone = entities.get("phone_number") or metadata.get("msisdn")

        payload = {
            "bundle_size": bundle,
            "amount": amount,
            "phone_number": phone,
            "session_id": state.session_id,
        }

        await self._client.buy_data(payload)

        return ActionResult(
            success=True,
            message=f"Buying a data bundle for {phone}. You will receive a confirmation SMS shortly.",
            metadata=payload,
        )

    async def _check_balance(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        phone = entities.get("phone_number") or metadata.get("msisdn")
        payload = {
            "phone_number": phone,
            "session_id": state.session_id,
        }
        resp = await self._client.check_balance(payload)

        balance = resp.get("balance") if isinstance(resp, dict) else None
        if balance is not None:
            msg = f"Your current balance is KES {balance}."
        else:
            msg = "I have requested your balance. You will receive an SMS shortly."

        return ActionResult(success=True, message=msg, metadata=payload)

    async def _activate_mpesa(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        phone = entities.get("phone_number") or metadata.get("msisdn")
        payload = {
            "phone_number": phone,
            "session_id": state.session_id,
        }
        await self._client.activate_mpesa(payload)
        msg = "I am activating M-PESA on your line. You will receive an SMS with the next steps."
        return ActionResult(success=True, message=msg, metadata=payload)

    async def _mpesa_reversal(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        tx_id = entities.get("transaction_id")
        payload = {
            "transaction_id": tx_id,
            "session_id": state.session_id,
        }
        await self._client.mpesa_reversal(payload)
        msg = f"I've started a reversal request for transaction {tx_id}. You will be updated via SMS."
        return ActionResult(success=True, message=msg, metadata=payload)

    async def _mpesa_statement(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        period = entities.get("period")
        phone = entities.get("phone_number") or metadata.get("msisdn")
        payload = {
            "phone_number": phone,
            "period": period,
            "session_id": state.session_id,
        }
        await self._client.mpesa_statement(payload)
        msg = "I have requested your M-PESA statement. You will receive it by SMS or email shortly."
        return ActionResult(success=True, message=msg, metadata=payload)

    async def _mpesa_pin_help(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        phone = entities.get("phone_number") or metadata.get("msisdn")
        payload = {
            "phone_number": phone,
            "session_id": state.session_id,
        }
        await self._client.mpesa_pin_help(payload)
        msg = "For your security, I have sent you instructions on how to reset your M-PESA PIN via SMS."
        return ActionResult(success=True, message=msg, metadata=payload)

    async def _get_puk(
        self,
        entities: Dict[str, Any],
        state: ConversationState,
        metadata: Dict[str, Any],
    ) -> ActionResult:
        phone = entities.get("phone_number") or metadata.get("msisdn")
        payload = {
            "phone_number": phone,
            "session_id": state.session_id,
        }
        await self._client.get_puk(payload)
        msg = "For your security, your PUK will be sent via SMS to your registered number."
        return ActionResult(success=True, message=msg, metadata=payload)


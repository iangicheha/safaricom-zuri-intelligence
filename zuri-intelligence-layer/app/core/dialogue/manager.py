from __future__ import annotations

"""
High-level dialogue orchestrator.

This is the only place that knows how to:
- load/update conversation state
- run NLU (intent + entities)
- apply safety policies
- call business actions
- format responses
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional

from app.config.settings import settings
from app.core.dialogue.decision import (
    decide_next_step,
    DialogueDecision,
    DecisionType,
)
from app.core.intents.detector import IntentDetector
from app.core.intents.registry import INTENT_REGISTRY
from app.core.nlu.entity_extractor import EntityExtractor
from app.llm.client import LLMClient, LLMError
from app.llm.prompt_builder import (
    build_intent_extraction_prompt,
    build_clarification_prompt,
)
from app.llm.response_parser import parse_structured_response
from app.responses.menu_fallback import render_main_menu
from app.responses.formatter import (
    format_clarification,
    format_handoff_message,
    format_system_error,
)
from app.safety.fallback import SafetyFallback
from app.slots.base import merge_entities
from app.state.manager import STATE_MANAGER
from app.state.models import ConversationState
from app.adapters.action_mapper import ActionMapper


@dataclass
class DialogueResult:
    reply: str
    intent: Optional[str]
    decision: str
    slots: Dict[str, Any]
    handoff: bool = False


class DialogueManager:
    def __init__(self) -> None:
        self._detector = IntentDetector(INTENT_REGISTRY)
        self._entities = EntityExtractor()
        self._fallback = SafetyFallback()
        self._actions = ActionMapper()
        self._llm: Optional[LLMClient] = (
            LLMClient() if settings.enable_llm_nlu or settings.enable_llm_clarification else None
        )

    async def handle_message(
        self,
        session_id: str,
        text: str,
        *,
        locale: str = "en-KE",
        metadata: Optional[Dict[str, Any]] = None,
        trace_id: Optional[str] = None,
    ) -> DialogueResult:
        state: ConversationState = STATE_MANAGER.get_or_create(session_id)

        # 1. Detect intent (deterministic baseline)
        prediction = self._detector.detect_prediction(text)
        intent = prediction.intent

        # 2. Extract entities / slots (deterministic)
        entities = self._entities.extract_for_intent(
            text=text,
            intent=intent,
            existing=state.slots,
        )

        # 2b. Optional LLM-assisted refinement for low-confidence / fallback
        if (
            self._llm
            and settings.enable_llm_nlu
            and (prediction.method == "fallback" or prediction.confidence < settings.min_intent_confidence)
        ):
            try:
                llm_result = await self._llm_assisted_nlu(text=text, locale=locale)
                if llm_result is not None:
                    intent, llm_slots = llm_result
                    entities = merge_entities(entities, llm_slots)
            except LLMError:
                # Fail closed: continue with deterministic path
                pass

        # 3. Evaluate conversation policy + slot completeness
        state_complete = (
            STATE_MANAGER.is_intent_complete(state, intent)
            if state.active_intent and intent
            else True
        )

        decision: DialogueDecision = decide_next_step(
            intent_name=intent.name,
            entities=entities,
            confidence=prediction.confidence,
            current_intent_name=state.active_intent,
            state_complete=state_complete,
        )

        # 4. Route based on decision
        if decision.decision == DecisionType.CLARIFY:
            reply = await self._handle_clarify(
                state,
                intent_name=decision.intent or intent.name,
                missing_slot=decision.missing_slot,
                last_user_text=text,
                locale=locale,
            )
            STATE_MANAGER.update_slots(state, entities)
            STATE_MANAGER.record_decision(state, decision.decision.value)
            return DialogueResult(
                reply=reply,
                intent=decision.intent or intent.name,
                decision=decision.decision.value,
                slots=state.slots,
                handoff=False,
            )

        if decision.decision == DecisionType.FALLBACK:
            reply = self._fallback.build_fallback_reply(text=text, locale=locale)
            return DialogueResult(
                reply=reply,
                intent=None,
                decision=decision.decision.value,
                slots=state.slots,
                handoff=False,
            )

        if decision.decision == DecisionType.HANDOFF:
            STATE_MANAGER.record_decision(state, decision.decision.value)
            state.is_handoff = True
            reply = format_handoff_message(locale=locale)
            return DialogueResult(
                reply=reply,
                intent=decision.intent,
                decision=decision.decision.value,
                slots=state.slots,
                handoff=True,
            )

        # Default: PROCEED
        try:
            action_result = await self._actions.execute(
                intent_name=decision.intent or intent.name,
                entities=entities,
                state=state,
                metadata=metadata or {},
            )
            STATE_MANAGER.update_slots(state, entities)
            STATE_MANAGER.update_intent(state, decision.intent or intent.name)
            STATE_MANAGER.record_decision(state, decision.decision.value)

            return DialogueResult(
                reply=action_result.message,
                intent=decision.intent or intent.name,
                decision=DecisionType.PROCEED.value,
                slots=state.slots,
                handoff=False,
            )
        except Exception:
            # Hard safety fallback – never surface raw errors to end-user
            safe_reply = format_system_error(locale=locale)
            return DialogueResult(
                reply=safe_reply,
                intent=None,
                decision="error",
                slots=state.slots,
                handoff=False,
            )

    async def _llm_assisted_nlu(
        self,
        *,
        text: str,
        locale: str,
    ) -> Optional[tuple[Any, Dict[str, Any]]]:
        """
        Use the LLM to propose an intent + slots, then validate against the registry.
        """

        if not self._llm:
            return None

        prompt = build_intent_extraction_prompt(user_text=text, locale=locale)
        raw = await self._llm.chat(
            messages=[
                {"role": "system", "content": prompt},
            ]
        )
        parsed = parse_structured_response(raw)

        intent_name = parsed.get("intent")
        if not intent_name:
            return None

        schema = INTENT_REGISTRY.get(intent_name)
        if not schema:
            return None

        slots = parsed.get("slots") or {}
        if not isinstance(slots, dict):
            slots = {}

        return schema, slots

    async def _handle_clarify(
        self,
        state: ConversationState,
        intent_name: str,
        missing_slot: Optional[str],
        last_user_text: str,
        locale: str,
    ) -> str:
        """
        Ask for missing information in a structured, Zuri-friendly way.
        """

        # Domain handler per intent (e.g. BuyAirtimeHandler)
        from app.intents.buy_airtime import BuyAirtimeHandler

        if intent_name == BuyAirtimeHandler.intent_name:
            handler = BuyAirtimeHandler()
            if missing_slot:
                return handler.clarify(missing_slot)

        # Optional LLM-generated clarification
        if self._llm and settings.enable_llm_clarification and missing_slot:
            try:
                prompt = build_clarification_prompt(
                    user_text=last_user_text,
                    missing_slot=missing_slot,
                    intent_name=intent_name,
                )
                question = await self._llm.chat(
                    messages=[{"role": "system", "content": prompt}],
                    temperature=0.0,
                )
                # Basic safety: trim and fall back if empty
                question = (question or "").strip()
                if question:
                    return question
            except LLMError:
                pass

        # Generic clarification text as safe default
        return format_clarification(missing_slot)


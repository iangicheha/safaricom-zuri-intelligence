#given intent + entities +confidence + state, what should we do next?
"""
This file can return only one of these decisions:

PROCEED → execute action

CLARIFY → ask for missing info

FALLBACK → menu / generic help

HANDOFF → human agent
"""

# app/core/dialogue/decision.py

from enum import Enum
from typing import Dict, Optional, Any

from app.core.intents.registry import INTENT_REGISTRY
from app.core.intents.schemas import IntentSchema
from app.core.dialogue.state_policy import StatePolicy, StateDecision


class DecisionType(str, Enum):
    PROCEED = "proceed"
    CLARIFY = "clarify"
    FALLBACK = "fallback"
    HANDOFF = "handoff"


class DialogueDecision:
    def __init__(
        self,
        decision: DecisionType,
        intent: Optional[str] = None,
        missing_slot: Optional[str] = None,
        reason: Optional[str] = None,
    ):
        self.decision = decision
        self.intent = intent
        self.missing_slot = missing_slot
        self.reason = reason


def decide_next_step(
    intent_name: str,
    entities: Dict[str, Any],
    confidence: float,
    *,
    current_intent_name: Optional[str] = None,
    state_complete: bool = True,
) -> DialogueDecision:
    """
    Core decision engine with state policy enforcement.
    """

    # 1. Intent must exist
    if not INTENT_REGISTRY.exists(intent_name):
        return DialogueDecision(
            decision=DecisionType.FALLBACK,
            reason="intent_not_found",
        )

    intent: IntentSchema = INTENT_REGISTRY.get(intent_name)

    current_intent = (
        INTENT_REGISTRY.get(current_intent_name)
        if current_intent_name
        else None
    )

    # 2. Confidence gate
    if intent.type == "user" and confidence < intent.confidence_threshold:
        return DialogueDecision(
            decision=DecisionType.CLARIFY,
            intent=intent_name,
            reason="low_confidence",
        )

    # 3. State policy enforcement
    policy = StatePolicy.evaluate(
        current_intent=current_intent,
        new_intent=intent,
        state_complete=state_complete,
    )

    if policy.decision == StateDecision.BLOCK:
        return DialogueDecision(
            decision=DecisionType.CLARIFY,
            intent=current_intent.name if current_intent else None,
            reason=policy.reason,
        )

    if policy.decision == StateDecision.OVERRIDE:
        # System-level override that results in handoff
        # We key this off the configured action instead of hard-coding an intent name
        if intent.action == "handoff_agent":
            return DialogueDecision(
                decision=DecisionType.HANDOFF,
                intent=intent.name,
            )

    # 4. Required slot check
    for slot in intent.required_slots:
        if slot not in entities or entities.get(slot) is None:
            return DialogueDecision(
                decision=DecisionType.CLARIFY,
                intent=intent.name,
                missing_slot=slot,
                reason="missing_required_slot",
            )

    # 5. All checks passed
    return DialogueDecision(
        decision=DecisionType.PROCEED,
        intent=intent.name,
    )

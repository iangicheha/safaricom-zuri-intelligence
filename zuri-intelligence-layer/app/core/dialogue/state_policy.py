#decides whether a new intent is allowed ,blocked, resumed or overide the current conversation

# app/core/dialogue/state_policy.py

from enum import Enum
from typing import Optional

from app.core.intents.schemas import IntentSchema


class StateDecision(str, Enum):
    ALLOW = "allow"            # allow intent switch / start
    CONTINUE = "continue"      # continue current intent
    BLOCK = "block"            # block intent switch
    OVERRIDE = "override"      # system intent overrides user flow


class StatePolicyResult:
    def __init__(
        self,
        decision: StateDecision,
        reason: Optional[str] = None,
    ):
        self.decision = decision
        self.reason = reason


class StatePolicy:
    """
    Enforces conversation rules:
    - intent switching
    - mid-flow protection
    - system intent overrides
    """

    @staticmethod
    def evaluate(
        current_intent: Optional[IntentSchema],
        new_intent: IntentSchema,
        state_complete: bool,
    ) -> StatePolicyResult:
        """
        Decide how to handle a new intent given the current conversation state.
        """

        # 1. No active intent → always allow
        if current_intent is None:
            return StatePolicyResult(
                decision=StateDecision.ALLOW,
                reason="no_active_intent",
            )

        # 2. System intents always override
        if new_intent.type == "system":
            return StatePolicyResult(
                decision=StateDecision.OVERRIDE,
                reason="system_intent_override",
            )

        # 3. Same intent → continue
        if current_intent.name == new_intent.name:
            return StatePolicyResult(
                decision=StateDecision.CONTINUE,
                reason="same_intent",
            )

        # 4. Current intent completed → allow switch
        if state_complete:
            return StatePolicyResult(
                decision=StateDecision.ALLOW,
                reason="previous_intent_completed",
            )

        # 5. Mid-flow interruption rules
        if not current_intent.allow_multi_turn:
            return StatePolicyResult(
                decision=StateDecision.BLOCK,
                reason="intent_not_interruptible",
            )

        # 6. Default: allow interruption
        return StatePolicyResult(
            decision=StateDecision.ALLOW,
            reason="intent_switch_allowed",
        )

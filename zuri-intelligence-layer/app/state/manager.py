#state manager answers 4 qn :
"""
1. who is this user/sesion
2. what intent are we currently in
3. what slot are we filling so far
4. Are we continuing or stating fresh
"""

# app/state/manager.py

from typing import Dict
from app.state.models import ConversationState
from app.state.store import STATE_STORE
from app.core.intents.schemas import IntentSchema

class StateManager:
    """
    Manages lifecycle of a conversation state.
    """

    def get_or_create(self, session_id: str) -> ConversationState:
        state = STATE_STORE.get(session_id)
        if state is None:
            state = ConversationState(session_id=session_id)
            STATE_STORE.save(state)
        return state

    def update_intent(self, state: ConversationState, intent_name: str):
        state.active_intent = intent_name
        STATE_STORE.save(state)

    def update_slots(self, state: ConversationState, entities: Dict[str, any]):
        for key, value in entities.items():
            if value is not None:
                state.slots[key] = value
        STATE_STORE.save(state)

    def record_decision(self, state: ConversationState, decision: str):
        state.last_decision = decision
        state.turns += 1
        STATE_STORE.save(state)

    def reset(self, state: ConversationState):
        STATE_STORE.clear(state.session_id)

    def is_intent_complete(
            self,
            state: ConversationState,
            intent: IntentSchema,
    ) -> bool:
        """
        An intent is complete if all the required slots are filled.
        """
        for slot in intent.required_slots:
            if slot not in state.slots:
                return False
            if state.slots.get(slot) is None:
                return False
        return True
    
    
STATE_MANAGER = StateManager()

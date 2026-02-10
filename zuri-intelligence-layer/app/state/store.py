#in memory replace later with redis
# app/state/store.py

from typing import Dict, Optional
from app.state.models import ConversationState


class StateStore:
    def __init__(self):
        self._states: Dict[str, ConversationState] = {}

    def get(self, session_id: str) -> Optional[ConversationState]:
        return self._states.get(session_id)

    def save(self, state: ConversationState) -> None:
        self._states[state.session_id] = state

    def clear(self, session_id: str) -> None:
        if session_id in self._states:
            del self._states[session_id]


STATE_STORE = StateStore()

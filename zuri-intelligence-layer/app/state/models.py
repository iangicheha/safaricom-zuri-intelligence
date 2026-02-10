# app/state/models.py

from typing import Dict, Optional, Any
from pydantic import BaseModel, Field


class ConversationState(BaseModel):
    session_id: str

    active_intent: Optional[str] = None

    # Per-session, per-intent slots. Use default_factory to avoid shared mutable defaults.
    slots: Dict[str, Any] = Field(default_factory=dict)

    last_decision: Optional[str] = None

    turns: int = 0

    is_handoff: bool = False

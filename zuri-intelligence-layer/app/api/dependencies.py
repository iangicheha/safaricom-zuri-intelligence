from __future__ import annotations

import uuid
from typing import Optional

from fastapi import Header

from app.config.settings import settings
from app.core.dialogue.manager import DialogueManager


_dialogue_manager = DialogueManager()


def get_dialogue_manager() -> DialogueManager:
    return _dialogue_manager


async def get_trace_id(x_trace_id: Optional[str] = Header(None)) -> str:
    """
    Ensure every request has a trace ID for logging / debugging.
    """

    if x_trace_id:
        return x_trace_id
    return f"zuri-{uuid.uuid4().hex}"


def resolve_session_id(provided: Optional[str]) -> str:
    if provided:
        return provided
    # Fallback session for callers that don't manage their own IDs
    return f"anon-{uuid.uuid4().hex}"


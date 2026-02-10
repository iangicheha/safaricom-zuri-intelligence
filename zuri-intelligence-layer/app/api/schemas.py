from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    External contract for /chat.
    """

    session_id: Optional[str] = Field(
        None,
        description="Stable session identifier from Zuri/WhatsApp. If omitted, a new one is generated.",
    )
    message: str = Field(..., description="Raw user utterance text.")
    channel: Optional[str] = Field(
        None, description="Optional channel identifier (e.g. whatsapp, web, ussd)."
    )
    locale: Optional[str] = Field(
        None, description="BCP47 locale code, e.g. en-KE, sw-KE."
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Opaque metadata from caller (msisdn, device, etc.).",
    )


class ChatResponse(BaseModel):
    session_id: str
    reply: str

    intent: Optional[str] = None
    decision: Optional[str] = None

    # Slot snapshot for debugging / analytics
    slots: Dict[str, Any] = Field(default_factory=dict)

    # True if we decided to hand off to a human agent
    handoff: bool = False

    # For observability / tracing
    trace_id: Optional[str] = None


class HealthResponse(BaseModel):
    status: str = "ok"
    environment: str


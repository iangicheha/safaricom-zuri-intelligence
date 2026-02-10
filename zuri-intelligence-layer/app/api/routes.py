from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.schemas import ChatRequest, ChatResponse, HealthResponse
from app.api.dependencies import (
    get_dialogue_manager,
    get_trace_id,
    resolve_session_id,
)
from app.config.settings import settings
from app.core.dialogue.manager import DialogueManager


logger = logging.getLogger("app.api")

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    return HealthResponse(environment=settings.environment)


@router.post("/chat", response_model=ChatResponse, tags=["chat"])
async def chat(
    payload: ChatRequest,
    dialogue: Annotated[DialogueManager, Depends(get_dialogue_manager)],
    trace_id: Annotated[str, Depends(get_trace_id)],
) -> ChatResponse:
    """
    Single-turn chat endpoint.

    Zuri (or WhatsApp integration) should call this for every user message.
    """

    session_id = resolve_session_id(payload.session_id)

    logger.info(
        "chat_request",
        extra={
            "trace_id": trace_id,
            "session_id": session_id,
            "channel": payload.channel,
        },
    )

    result = await dialogue.handle_message(
        session_id=session_id,
        text=payload.message,
        locale=payload.locale or "en-KE",
        metadata=payload.metadata,
        trace_id=trace_id,
    )

    logger.info(
        "chat_response",
        extra={
            "trace_id": trace_id,
            "session_id": session_id,
            "intent": result.intent,
            "decision": result.decision,
            "handoff": result.handoff,
        },
    )

    return ChatResponse(
        session_id=session_id,
        reply=result.reply,
        intent=result.intent,
        decision=result.decision,
        slots=result.slots,
        handoff=result.handoff,
        trace_id=trace_id,
    )


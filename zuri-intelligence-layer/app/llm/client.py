from __future__ import annotations

"""
LLM client abstraction.

This wraps HTTP calls to an OpenAI-compatible chat API with:
- timeouts
- basic retries
- minimal observability hooks

The implementation is intentionally conservative so that the system remains
robust even if the LLM is temporarily unavailable.
"""

import json
from typing import Any, Dict, List, Optional

import httpx

from app.config.settings import settings


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self) -> None:
        self._base_url = (
            str(settings.llm_base_url).rstrip("/")
            if settings.llm_base_url
            else "https://api.openai.com/v1"
        )
        self._model = settings.llm_model
        self._api_key = settings.llm_api_key
        self._timeout = settings.llm_timeout_seconds
        self._max_retries = settings.llm_max_retries

    async def chat(
        self,
        messages: List[Dict[str, str]],
        *,
        temperature: float = 0.2,
        response_format: Optional[Dict[str, Any]] = None,
    ) -> str:
        if not self._api_key:
            # In lower environments we may run without an LLM; the caller
            # should fall back to deterministic flows.
            raise LLMError("LLM API key not configured")

        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload: Dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "temperature": temperature,
        }
        if response_format:
            payload["response_format"] = response_format

        last_err: Optional[Exception] = None
        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    resp = await client.post(
                        f"{self._base_url}/chat/completions",
                        headers=headers,
                        content=json.dumps(payload),
                    )
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"]
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                if attempt >= self._max_retries:
                    break

        raise LLMError(f"LLM request failed after retries: {last_err}")


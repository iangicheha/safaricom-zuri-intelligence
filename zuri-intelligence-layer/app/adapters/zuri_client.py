from __future__ import annotations

"""
Thin client around Zuri / Safaricom backend APIs.

In production this should wrap:
- authentication
- base URLs per environment
- retries / timeouts
"""

from typing import Any, Dict, Optional

import httpx

from app.config.settings import settings


class ZuriClientError(RuntimeError):
    pass


class ZuriClient:
    """
    HTTP client for Zuri / Safaricom backend APIs.

    All network details (URL, auth, retries) are centralized here so that
    higher layers only think in terms of domain actions.
    """

    def __init__(self) -> None:
        if not settings.zuri_base_url:
            # In local/dev you can run without a real backend; ActionMapper
            # should be prepared to handle this gracefully.
            self._base_url: Optional[str] = None
        else:
            self._base_url = str(settings.zuri_base_url).rstrip("/")

        self._api_key = settings.zuri_api_key
        self._timeout = settings.zuri_timeout_seconds
        self._max_retries = settings.zuri_max_retries

    async def _post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not self._base_url:
            # No backend configured – behave as a safe mock.
            return {"status": "mock", "path": path, "payload": payload}

        url = f"{self._base_url}/{path.lstrip('/')}"
        headers = {
            "Content-Type": "application/json",
        }
        if self._api_key:
            # Adjust the header name according to your gateway expectations.
            headers["Authorization"] = f"Bearer {self._api_key}"

        last_err: Optional[Exception] = None
        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    resp = await client.post(url, json=payload, headers=headers)
                resp.raise_for_status()
                return resp.json()
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                if attempt >= self._max_retries:
                    break

        raise ZuriClientError(f"Zuri backend request failed after retries: {last_err}")

    # --- High-level domain methods (URLs are placeholders; align with your backend) ---

    async def buy_airtime(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/airtime/purchase", payload)

    async def buy_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/data/purchase", payload)

    async def check_balance(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/account/balance", payload)

    async def activate_mpesa(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/mpesa/activate", payload)

    async def mpesa_reversal(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/mpesa/reversal", payload)

    async def mpesa_statement(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/mpesa/statement", payload)

    async def mpesa_pin_help(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/mpesa/pin-help", payload)

    async def get_puk(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._post("/v1/account/puk", payload)


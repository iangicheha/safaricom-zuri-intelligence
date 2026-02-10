from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, Iterable

from app.core.intents.schemas import IntentSchema
from app.slots.amount import AmountExtractor
from app.slots.bundle_size import BundleSizeExtractor
from app.slots.payment_method import PaymentMethodExtractor
from app.slots.period import PeriodExtractor
from app.slots.transaction_id import TransactionIdExtractor
from app.utils.normalization import normalize_text


_KE_PHONE = re.compile(r"\b(?:\+?254|0)?7\d{8}\b")


@dataclass(frozen=True)
class EntityExtractor:
    """
    Deterministic entity extractor for product baseline.
    Uses slot extractors + a few globally useful extractors (e.g. phone_number).
    """

    def extract_for_intent(
        self,
        text: str,
        intent: IntentSchema,
        *,
        existing: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        t = normalize_text(text)
        entities: Dict[str, Any] = dict(existing or {})

        slot_names = list(intent.required_slots) + list(intent.optional_slots)
        extracted = self._extract_slots(t, slot_names)
        for k, v in extracted.items():
            if v is not None:
                entities[k] = v

        # Cross-intent helpers
        if "phone_number" in slot_names and entities.get("phone_number") is None:
            phone = self._extract_ke_phone(t)
            if phone is not None:
                entities["phone_number"] = phone

        return entities

    def _extract_slots(self, text: str, slot_names: Iterable[str]) -> Dict[str, Any]:
        extractors = {
            "amount": AmountExtractor(),
            "bundle_size": BundleSizeExtractor(),
            "payment_method": PaymentMethodExtractor(),
            "period": PeriodExtractor(),
            "transaction_id": TransactionIdExtractor(),
        }

        out: Dict[str, Any] = {}
        for name in slot_names:
            extractor = extractors.get(name)
            if extractor is None:
                # Unknown slot → leave for other layers (LLM, business logic, etc.)
                out[name] = None
                continue
            out[name] = extractor.extract(text)
        return out

    def _extract_ke_phone(self, text: str) -> str | None:
        m = _KE_PHONE.search(text.replace(" ", ""))
        if not m:
            return None
        raw = m.group(0)
        # Normalize to 2547XXXXXXXX
        digits = re.sub(r"\D", "", raw)
        if digits.startswith("0"):
            digits = "254" + digits[1:]
        if digits.startswith("254") and len(digits) == 12:
            return digits
        return raw

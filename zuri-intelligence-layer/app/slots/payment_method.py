from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.utils.normalization import normalize_text


@dataclass(frozen=True)
class PaymentMethodExtractor:
    slot_name: str = "payment_method"

    def extract(self, text: str) -> Optional[str]:
        t = normalize_text(text).lower()
        if "mpesa" in t or "m-pesa" in t:
            return "mpesa"
        if "card" in t or "visa" in t or "mastercard" in t:
            return "card"
        if "cash" in t:
            return "cash"
        return None

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from app.utils.normalization import normalize_text


_AMOUNT = re.compile(r"(?:kes|ksh|kshs)?\s*(\d{1,7})(?:\.\d{1,2})?\b", re.IGNORECASE)


@dataclass(frozen=True)
class AmountExtractor:
    slot_name: str = "amount"

    def extract(self, text: str) -> Optional[int]:
        t = normalize_text(text)
        m = _AMOUNT.search(t)
        if not m:
            return None
        try:
            return int(m.group(1))
        except ValueError:
            return None

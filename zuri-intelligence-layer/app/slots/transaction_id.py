from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from app.utils.normalization import normalize_text


_TXN = re.compile(r"\b([A-Z0-9]{8,20})\b")


@dataclass(frozen=True)
class TransactionIdExtractor:
    slot_name: str = "transaction_id"

    def extract(self, text: str) -> Optional[str]:
        t = normalize_text(text).upper()
        m = _TXN.search(t)
        if not m:
            return None
        return m.group(1)

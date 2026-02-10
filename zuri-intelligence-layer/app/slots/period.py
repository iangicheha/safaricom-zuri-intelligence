from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from app.utils.normalization import normalize_text


_DAYS = re.compile(r"\b(\d{1,3})\s*(?:day|days)\b", re.IGNORECASE)


@dataclass(frozen=True)
class PeriodExtractor:
    slot_name: str = "period"

    def extract(self, text: str) -> Optional[str]:
        t = normalize_text(text).lower()
        if "daily" in t or "today" in t:
            return "daily"
        if "weekly" in t or "week" in t:
            return "weekly"
        if "monthly" in t or "month" in t:
            return "monthly"
        m = _DAYS.search(t)
        if m:
            return f"{m.group(1)}_days"
        return None

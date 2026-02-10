from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Tuple

from app.utils.normalization import normalize_text


_BUNDLE = re.compile(r"\b(\d+(?:\.\d+)?)\s*(gb|g|mb|m)\b", re.IGNORECASE)


def _to_mb(value: float, unit: str) -> int:
    unit = unit.lower()
    if unit in ("gb", "g"):
        return int(round(value * 1024))
    return int(round(value))


@dataclass(frozen=True)
class BundleSizeExtractor:
    slot_name: str = "bundle_size"

    def extract(self, text: str) -> Optional[str]:
        t = normalize_text(text)
        m = _BUNDLE.search(t)
        if not m:
            return None
        value = float(m.group(1))
        unit = m.group(2)
        mb = _to_mb(value, unit)
        # Canonical representation
        if mb % 1024 == 0:
            return f"{mb // 1024}GB"
        return f"{mb}MB"

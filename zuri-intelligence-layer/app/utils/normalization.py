from __future__ import annotations

import re


_WS = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """
    Basic, product-safe normalization:
    - coerce to str
    - trim
    - collapse whitespace
    - keep original casing decisions to downstream components
    """
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    text = text.strip()
    text = _WS.sub(" ", text)
    return text

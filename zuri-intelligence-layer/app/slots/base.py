from __future__ import annotations

from typing import Any, Dict, Optional, Protocol


class SlotExtractor(Protocol):
    """
    Product-level contract for slot extractors.
    Implementations should be deterministic and side-effect free.
    """

    slot_name: str

    def extract(self, text: str) -> Optional[Any]:
        ...


def merge_entities(existing: Dict[str, Any], extracted: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge extracted entities into existing ones (extracted wins if non-None).
    """
    merged = dict(existing)
    for k, v in extracted.items():
        if v is not None:
            merged[k] = v
    return merged

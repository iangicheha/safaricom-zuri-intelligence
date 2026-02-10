#maps user text -> IntentSchema

# app/core/intents/detector.py

from dataclasses import dataclass
from typing import Optional

from app.core.intents.registry import IntentRegistry
from app.core.intents.schemas import IntentSchema


@dataclass(frozen=True)
class IntentPrediction:
    intent: IntentSchema
    confidence: float
    matched_keyword: Optional[str] = None
    method: str = "keywords"


class IntentDetector:
    def __init__(self, registry: IntentRegistry):
        self.registry = registry

    def detect(self, text: str) -> IntentSchema:
        return self.detect_prediction(text).intent

    def detect_prediction(self, text: str) -> IntentPrediction:
        """
        Resolve user text to a single intent.
        Product-grade contract:
        - Deterministic, config-driven baseline using IntentSchema.keywords
        - Always returns a valid IntentSchema (fallback enforced at registry level)
        - Ready to be extended with ML / LLM reranking later.
        """

        normalized = (text or "").lower()

        # 1. Exact / keyword match (baseline, config-driven)
        for intent in self.registry.all():
            for kw in intent.keywords:
                if kw and kw.lower() in normalized:
                    return IntentPrediction(
                        intent=intent,
                        confidence=0.9,
                        matched_keyword=kw,
                        method="keywords",
                    )

        # 2. Fallback intent
        return IntentPrediction(
            intent=self.registry.get_fallback(),
            confidence=0.0,
            matched_keyword=None,
            method="fallback",
        )

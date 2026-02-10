#authoritative in memory index of all intents
""" it only answers 3 questions:
-what intents exists
-is this intent allowed
-what are its rule
"""

# app/core/intents/registry.py

from typing import Optional, List, Dict

from app.core.intents.schemas import IntentSchema
from app.core.intents.loader import load_intent_definitions, IntentLoadError


class IntentRegistry:
    """
    Central, read-only registry for all intents.
    """

    def __init__(self):
        try:
            catalog = load_intent_definitions()
        except IntentLoadError as e:
            raise RuntimeError(f"Failed to initialize intent registry: {e}")

        # Internal immutable catalog of intents keyed by name
        self._intents: Dict[str, IntentSchema] = dict(catalog.intents)

    def get(self, intent_name: str) -> Optional[IntentSchema]:
        return self._intents.get(intent_name)

    def exists(self, intent_name: str) -> bool:
        return intent_name in self._intents

    def all(self) -> List[IntentSchema]:
        """
        Product-level API: enumerate all registered intents.
        Order is not guaranteed and should not be relied on for business logic.
        """
        return list(self._intents.values())

    def list_user_intents(self) -> List[str]:
        return [
            name
            for name, intent in self._intents.items()
            if intent.type == "user"
        ]

    def list_system_intents(self) -> List[str]:
        return [
            name
            for name, intent in self._intents.items()
            if intent.type == "system"
        ]

    def get_fallback(self) -> IntentSchema:
        """
        Return the configured fallback/system intent.

        Contract:
        - There must be exactly one intent that acts as the global fallback.
        - Today we select the first system intent named 'fallback' if present,
          otherwise the first system intent.
        """
        # Prefer an explicit 'fallback' intent
        explicit = self._intents.get("fallback")
        if explicit and explicit.type == "system":
            return explicit

        # Otherwise any system intent
        for intent in self._intents.values():
            if intent.type == "system":
                return intent

        raise RuntimeError("No system fallback intent configured in INTENT_REGISTRY")


# Singleton instance
INTENT_REGISTRY = IntentRegistry()
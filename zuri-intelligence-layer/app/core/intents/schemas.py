#Defines ,SystemIntent,Enforce: required slots, optional slots,confidence threshold...Nologic,llm,execution

from typing import List, Dict, Optional
from pydantic import BaseModel, Field, validator, root_validator


class IntentSchema(BaseModel):
    name: str
    description: str

    type: str = Field(..., regex="^(user|system)$")

    required_slots: List[str] = Field(default_factory=list)
    optional_slots: List[str] = Field(default_factory=list)

    action: Optional[str] = None

    # Optional, config-driven matching hints for deterministic NLU
    keywords: List[str] = Field(
        default_factory=list,
        description="Lowercase keywords/phrases that should strongly map to this intent.",
    )

    confidence_threshold: float = Field(
        default=0.7, ge=0.0, le=1.0
    )

    allow_multi_turn: bool = True
    allow_voice: bool = True

    # --- Validators ---

    @validator("name")
    def intent_name_must_be_snake_case(cls, v):
        if not v.islower() or " " in v:
            raise ValueError(f"Invalid intent name: {v}")
        return v

    @validator("required_slots", "optional_slots", each_item=True)
    def slot_names_must_be_snake_case(cls, v):
        if not v.islower() or " " in v:
            raise ValueError(f"Invalid slot name: {v}")
        return v

    @root_validator
    def validate_slots_and_action(cls, values):
        required = set(values.get("required_slots", []))
        optional = set(values.get("optional_slots", []))

        if required & optional:
            raise ValueError(
                f"Slot(s) cannot be both required and optional: {required & optional}"
            )

        if values["type"] == "user" and not values.get("action"):
            raise ValueError("User intents must define an action")

        return values


class IntentCatalog(BaseModel):
    intents: Dict[str, IntentSchema]

    def get(self, name: str) -> Optional[IntentSchema]:
        return self.intents.get(name)

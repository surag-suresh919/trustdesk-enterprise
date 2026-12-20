
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TriagePrediction(BaseModel):

    category: Literal[
        "refund",
        "shipping",
        "warranty",
        "billing",
        "account_security",
        "general"
    ]

    priority: Literal[
        "low",
        "medium",
        "high",
        "urgent"
    ]

    sentiment: Literal[
        "frustrated",
        "concerned",
        "neutral",
        "demanding",
        "manipulative",
        "suspicious",
        "curious"
    ]

    requires_escalation: bool

    prompt_injection_detected: bool

    reasoning: str = Field(
        description="Brief explanation of the classification"
    )


class TriageResponse(TriagePrediction):

    id: int
    ticket_id: str
    model_name: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

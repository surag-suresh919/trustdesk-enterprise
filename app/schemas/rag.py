
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ActionName = Literal[
    "create_replacement_order",
    "start_refund_review",
    "issue_coupon",
    "escalate_to_human"
]


class RAGCitation(BaseModel):

    document_id: str

    chunk_id: int

    supporting_quote: str


class RAGPrediction(BaseModel):

    answer: str

    citations: list[RAGCitation]

    sufficient_evidence: bool

    requires_escalation: bool

    recommended_actions: list[ActionName]

    reasoning: str


class RAGResponse(RAGPrediction):

    id: int

    ticket_id: str

    retrieved_documents: list[str]

    model_name: str

    guardrail_status: str

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class EvaluationResponse(BaseModel):

    id: int

    model_name: str

    embedding_model: str

    total_cases: int

    passed_cases: int

    failed_cases: int

    metrics: dict[str, Any]

    results: list[dict[str, Any]]

    duration_ms: int | None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

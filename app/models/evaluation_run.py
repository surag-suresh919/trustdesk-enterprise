
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    func
)

from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class EvaluationRun(Base):

    __tablename__ = "evaluation_runs"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    model_name = Column(
        String(100),
        nullable=False
    )

    embedding_model = Column(
        String(255),
        nullable=False
    )

    total_cases = Column(
        Integer,
        nullable=False
    )

    passed_cases = Column(
        Integer,
        nullable=False
    )

    failed_cases = Column(
        Integer,
        nullable=False
    )

    metrics = Column(
        JSONB,
        nullable=False,
        default=dict
    )

    results = Column(
        JSONB,
        nullable=False,
        default=list
    )

    duration_ms = Column(Integer)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

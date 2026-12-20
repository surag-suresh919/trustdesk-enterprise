
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime,
    func
)

from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class AITrace(Base):

    __tablename__ = "ai_traces"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    ticket_id = Column(
        String(50),
        ForeignKey("tickets.ticket_id"),
        nullable=False,
        index=True
    )

    run_type = Column(
        String(50),
        nullable=False
    )

    retrieved_documents = Column(
        JSONB,
        default=list,
        nullable=False
    )

    tool_actions = Column(
        JSONB,
        default=list,
        nullable=False
    )

    guardrail_status = Column(
        String(50),
        nullable=False
    )

    final_status = Column(
        String(50),
        nullable=False
    )

    model_name = Column(
        String(100),
        nullable=False
    )

    duration_ms = Column(Integer)

    error_message = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

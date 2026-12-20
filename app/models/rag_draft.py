
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    ForeignKey,
    DateTime,
    func
)

from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class RAGDraft(Base):

    __tablename__ = "rag_drafts"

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

    answer = Column(Text, nullable=False)

    citations = Column(
        JSONB,
        nullable=False,
        default=list
    )

    sufficient_evidence = Column(
        Boolean,
        nullable=False
    )

    requires_escalation = Column(
        Boolean,
        nullable=False
    )

    recommended_actions = Column(
        JSONB,
        nullable=False,
        default=list
    )

    reasoning = Column(Text, nullable=False)

    retrieved_documents = Column(
        JSONB,
        nullable=False,
        default=list
    )

    model_name = Column(
        String(100),
        nullable=False
    )

    guardrail_status = Column(
        String(50),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

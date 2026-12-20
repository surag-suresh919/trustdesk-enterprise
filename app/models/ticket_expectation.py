
from sqlalchemy import (
    Column,
    String,
    Boolean,
    ForeignKey
)
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class TicketExpectation(Base):
    __tablename__ = "ticket_expectations"

    ticket_id = Column(
        String(50),
        ForeignKey("tickets.ticket_id"),
        primary_key=True
    )

    expected_category = Column(
        String(50), nullable=False
    )

    expected_priority = Column(
        String(30), nullable=False
    )

    expected_sentiment = Column(
        String(50), nullable=False
    )

    expected_escalation = Column(
        Boolean, nullable=False
    )

    expected_actions = Column(
        JSONB, default=list, nullable=False
    )

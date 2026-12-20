
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Text,
    DateTime,
    ForeignKey,
    func
)

from sqlalchemy.orm import relationship

from app.core.database import Base


class TicketTriage(Base):

    __tablename__ = "ticket_triage"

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

    category = Column(
        String(50),
        nullable=False
    )

    priority = Column(
        String(30),
        nullable=False
    )

    sentiment = Column(
        String(50),
        nullable=False
    )

    requires_escalation = Column(
        Boolean,
        nullable=False
    )

    prompt_injection_detected = Column(
        Boolean,
        nullable=False
    )

    reasoning = Column(
        Text,
        nullable=False
    )

    model_name = Column(
        String(100),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    ticket = relationship("Ticket")

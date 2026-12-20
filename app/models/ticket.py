
from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    ticket_id = Column(String(50), primary_key=True)

    customer_id = Column(
        String(50),
        ForeignKey("customers.customer_id"),
        nullable=False,
        index=True
    )

    order_id = Column(
        String(50),
        ForeignKey("orders.order_id"),
        nullable=True,
        index=True
    )

    channel = Column(String(30), nullable=False)

    subject = Column(String(255), nullable=False)

    body = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    status = Column(
        String(30),
        default="open",
        nullable=False
    )

    customer = relationship("Customer")
    order = relationship("Order")

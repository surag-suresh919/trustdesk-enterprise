
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Numeric,
    ForeignKey
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.core.database import Base


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(String(50), primary_key=True)

    customer_id = Column(
        String(50),
        ForeignKey("customers.customer_id"),
        nullable=False,
        index=True
    )

    status = Column(String(30), nullable=False)

    placed_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    delivered_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    eligible_return_until = Column(
        DateTime(timezone=True),
        nullable=True
    )

    total = Column(Numeric(12, 2), nullable=False)

    currency = Column(String(3), nullable=False)

    payment_status = Column(String(30), nullable=False)

    tracking_number = Column(String(100), nullable=True)

    items = Column(JSONB, default=list, nullable=False)

    customer = relationship("Customer")

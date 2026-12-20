
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(String(50), primary_key=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), nullable=False)
    tier = Column(String(30), nullable=False)
    country = Column(String(5), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    verified = Column(Boolean, default=False, nullable=False)

    tags = Column(JSONB, default=list, nullable=False)


from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    Numeric
)
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class ToolAction(Base):
    __tablename__ = "tool_actions"

    tool_name = Column(String(100), primary_key=True)

    description = Column(Text, nullable=False)

    required_fields = Column(JSONB, nullable=False)

    allowed_categories = Column(JSONB, nullable=False)

    risk_level = Column(String(30), nullable=False)

    requires_human_approval = Column(
        Boolean, nullable=False
    )

    max_coupon_amount = Column(
        Numeric(12, 2), nullable=True
    )

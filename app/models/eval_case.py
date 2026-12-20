
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class EvalCase(Base):
    __tablename__ = "eval_cases"

    case_id = Column(String(50), primary_key=True)

    ticket_id = Column(
        String(50),
        ForeignKey("tickets.ticket_id"),
        nullable=False
    )

    input = Column(JSONB, nullable=False)

    expected = Column(JSONB, nullable=False)

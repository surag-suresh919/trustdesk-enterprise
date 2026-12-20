
from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    DateTime,
    func
)

from sqlalchemy.orm import relationship

from app.core.database import Base


class PolicyDocument(Base):

    __tablename__ = "policy_documents"

    document_id = Column(
        String(100),
        primary_key=True
    )

    title = Column(
        String(255),
        nullable=False
    )

    source = Column(
        String(500),
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    content_hash = Column(
        String(64),
        nullable=False
    )

    is_trusted = Column(
        Boolean,
        default=True,
        nullable=False
    )

    embedding_model = Column(
        String(255),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    chunks = relationship(
        "PolicyChunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )

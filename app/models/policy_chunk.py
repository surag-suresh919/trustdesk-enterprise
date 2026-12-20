
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import relationship

from pgvector.sqlalchemy import Vector

from app.core.database import Base


class PolicyChunk(Base):

    __tablename__ = "policy_chunks"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chunk_index",
            name="uq_policy_document_chunk"
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    document_id = Column(
        String(100),
        ForeignKey(
            "policy_documents.document_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    chunk_index = Column(
        Integer,
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    embedding = Column(
        Vector(384),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    document = relationship(
        "PolicyDocument",
        back_populates="chunks"
    )

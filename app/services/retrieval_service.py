
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings

from app.ai.embeddings import embed_text

from app.models.policy_document import PolicyDocument
from app.models.policy_chunk import PolicyChunk


def retrieve_policies(
    db: Session,
    query: str,
    top_k: int = 4
):

    if not query.strip():
        return []

    query_embedding = embed_text(query)

    distance = PolicyChunk.embedding.cosine_distance(
        query_embedding
    )

    statement = (
        select(
            PolicyChunk,
            PolicyDocument.title,
            distance.label("distance")
        )
        .join(
            PolicyDocument,
            PolicyDocument.document_id
            == PolicyChunk.document_id
        )
        .where(
            PolicyDocument.is_trusted.is_(True),
            PolicyDocument.embedding_model
            == settings.EMBEDDING_MODEL
        )
        .order_by(distance.asc())
        .limit(top_k)
    )

    rows = db.execute(statement).all()

    return [
        {
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "title": title,
            "content": chunk.content,
            "chunk_index": chunk.chunk_index,
            "similarity": round(
                1 - float(distance_value),
                4
            )
        }

        for chunk, title, distance_value in rows
    ]

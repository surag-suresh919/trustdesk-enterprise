
import hashlib

from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import settings

from app.models.policy_document import PolicyDocument
from app.models.policy_chunk import PolicyChunk

from app.ai.chunking import chunk_text
from app.ai.embeddings import embed_documents


def ingest_policy(
    db: Session,
    path: Path
):

    document_id = path.stem

    content = path.read_text(
        encoding="utf-8"
    ).strip()

    if not content:
        raise ValueError(
            f"Empty document: {path.name}"
        )

    content_hash = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    is_trusted = (
        document_id != "KB-ADVERSARIAL-001"
    )

    existing = db.get(
        PolicyDocument,
        document_id
    )

    if (
        existing
        and existing.content_hash == content_hash
        and existing.embedding_model == settings.EMBEDDING_MODEL
        and existing.is_trusted == is_trusted
    ):

        return {
            "document_id": document_id,
            "status": "skipped",
            "chunks": len(existing.chunks)
        }

    title = content.splitlines()[0].lstrip("# ").strip()

    chunks = chunk_text(content)

    embeddings = embed_documents(chunks)

    try:

        if existing:

            document = existing

            document.chunks.clear()

            db.flush()

        else:

            document = PolicyDocument(
                document_id=document_id
            )

            db.add(document)

        document.title = title
        document.source = str(path)
        document.content = content
        document.content_hash = content_hash
        document.is_trusted = is_trusted
        document.embedding_model = settings.EMBEDDING_MODEL

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):

            document.chunks.append(
                PolicyChunk(
                    chunk_index=index,
                    content=chunk,
                    embedding=embedding
                )
            )

        db.commit()

    except Exception:

        db.rollback()

        raise

    return {
        "document_id": document_id,
        "status": "ingested",
        "chunks": len(chunks)
    }


from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import settings


EMBEDDING_DIMENSIONS = 384


@lru_cache(maxsize=1)
def get_embedding_model():

    model = SentenceTransformer(
        settings.EMBEDDING_MODEL
    )

    dimensions = model.get_sentence_embedding_dimension()

    if dimensions != EMBEDDING_DIMENSIONS:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSIONS} dimensions, "
            f"received {dimensions}"
        )

    return model


def embed_text(text: str) -> list[float]:

    model = get_embedding_model()

    embedding = model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def embed_documents(
    documents: list[str]
) -> list[list[float]]:

    if not documents:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        documents,
        batch_size=32,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings.tolist()

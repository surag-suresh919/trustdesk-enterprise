
from app.ai.embeddings import get_embedding_model


def chunk_text(
    text: str,
    chunk_size: int = 200,
    overlap: int = 40
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk overlap")

    if not text.strip():
        return []

    model = get_embedding_model()

    tokenizer = model.tokenizer

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False,
        truncation=False
    )

    max_tokens = (
        model.max_seq_length
        - tokenizer.num_special_tokens_to_add(pair=False)
    )

    if chunk_size > max_tokens:
        raise ValueError(
            "Chunk size exceeds model input limit"
        )

    chunks = []

    step = chunk_size - overlap

    for start in range(0, len(token_ids), step):

        end = start + chunk_size

        chunk_ids = token_ids[start:end]

        chunk = tokenizer.decode(
            chunk_ids,
            skip_special_tokens=True
        )

        if chunk.strip():
            chunks.append(chunk)

        if end >= len(token_ids):
            break

    return chunks

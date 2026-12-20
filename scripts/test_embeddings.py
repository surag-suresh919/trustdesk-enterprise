
from app.ai.embeddings import embed_text


def main():

    print("Loading embedding model...", flush=True)

    text = "Customer received damaged earbuds."

    vector = embed_text(text)

    print("Text:", text)

    print("Embedding dimensions:", len(vector))

    print("First 10 values:", vector[:10])

    print("Embedding test completed.")


if __name__ == "__main__":
    main()

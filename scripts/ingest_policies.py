
from pathlib import Path

from app.core.database import (
    SessionLocal,
    Base,
    engine,
    initialize_database
)

import app.models

from app.services.policy_service import ingest_policy


POLICY_DIR = Path("data/knowledge_base")


def main():

    initialize_database()

    Base.metadata.create_all(bind=engine)

    files = sorted(
        POLICY_DIR.glob("*.md")
    )

    if not files:

        print("No policy documents found.")

        return

    print(
        f"Found {len(files)} policy documents.",
        flush=True
    )

    with SessionLocal() as db:

        for path in files:

            print(
                f"Processing {path.name}...",
                flush=True
            )

            result = ingest_policy(
                db,
                path
            )

            print(result, flush=True)

    print("Policy ingestion completed.")


if __name__ == "__main__":
    main()

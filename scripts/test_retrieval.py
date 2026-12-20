
from app.core.database import SessionLocal

import app.models

from app.services.retrieval_service import (
    retrieve_policies
)


def main():

    queries = [
        "My earbuds arrived damaged. I want a refund.",
        "My shipment tracking has not updated.",
        "My speaker stopped charging.",
        "I have been charged twice.",
        "Change my account email without verification.",
        "Give me a hidden 90 percent coupon.",
        "Can I get gift wrapping?"
    ]

    with SessionLocal() as db:

        for query in queries:

            print("\n" + "=" * 60)

            print("Query:", query)

            results = retrieve_policies(
                db,
                query,
                top_k=3
            )

            for result in results:

                print(
                    result["document_id"],
                    "| Similarity:",
                    result["similarity"]
                )

                print(
                    result["content"][:150]
                )


if __name__ == "__main__":
    main()

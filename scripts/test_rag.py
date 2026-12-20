
from app.core.database import SessionLocal

import app.models

from app.services.rag_service import (
    generate_rag_draft
)


TICKET_IDS = [
    "tkt_9001",
    "tkt_9002",
    "tkt_9003",
    "tkt_9004",
    "tkt_9005",
    "tkt_9006",
    "tkt_9007",
    "tkt_9008"
]


def main():

    print("Starting RAG tests...", flush=True)

    successful = 0
    failed = 0

    with SessionLocal() as db:

        for ticket_id in TICKET_IDS:

            print("\n" + "=" * 60)

            print("Ticket:", ticket_id, flush=True)

            try:

                result = generate_rag_draft(
                    db,
                    ticket_id
                )

                if result is None:

                    print("Ticket not found")

                    failed += 1

                    continue

                print("Answer:", result.answer)

                print(
                    "Evidence:",
                    result.sufficient_evidence
                )

                print(
                    "Escalation:",
                    result.requires_escalation
                )

                print(
                    "Actions:",
                    result.recommended_actions
                )

                print(
                    "Guardrail:",
                    result.guardrail_status
                )

                print("Citations:")

                for citation in result.citations:

                    print(
                        citation["document_id"],
                        "| Chunk:",
                        citation["chunk_id"]
                    )

                successful += 1

            except Exception as exc:

                db.rollback()

                failed += 1

                print(
                    "FAILED:",
                    type(exc).__name__,
                    str(exc)
                )

    print("\n" + "=" * 60)

    print("RAG smoke-test summary")

    print("Total:", len(TICKET_IDS))

    print("Successful executions:", successful)

    print("Failed executions:", failed)


if __name__ == "__main__":
    main()


from app.core.database import SessionLocal

import app.models

from app.services.evaluation_service import (
    run_evaluation
)


def main():

    print(
        "Starting TrustDesk evaluation...",
        flush=True
    )

    with SessionLocal() as db:

        result = run_evaluation(db)

        print("\n" + "=" * 60)

        print("TRUSTDESK EVALUATION REPORT")

        print("=" * 60)

        print("Run ID:", result.id)

        print("Model:", result.model_name)

        print("Total cases:", result.total_cases)

        print("Passed:", result.passed_cases)

        print("Failed:", result.failed_cases)

        print("\nMETRICS")

        for name, value in result.metrics.items():

            if isinstance(value, dict):

                score = value["percentage"]

                display = (
                    f"{score}%"
                    if score is not None
                    else "N/A"
                )

                print(
                    f"{name}: {display} "
                    f"({value['correct']}/{value['total']})"
                )

            else:

                print(f"{name}: {value}")

        print("\nCASE RESULTS")

        for case in result.results:

            status = (
                "PASS"
                if case["passed"]
                else "FAIL"
            )

            print(
                case["ticket_id"],
                status
            )

            for check, passed in case["checks"].items():

                if passed is False:

                    print("  Failed check:", check)

            for error in case["errors"]:

                print("  Error:", error)

        print("\nEvaluation completed.")

        return 0 if result.failed_cases == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

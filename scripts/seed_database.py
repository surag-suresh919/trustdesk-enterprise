
import json
from pathlib import Path
from datetime import datetime

from sqlalchemy.dialects.postgresql import insert

from app.core.database import (
    Base,
    engine,
    SessionLocal
)

from app.models import (
    Customer,
    Order,
    Ticket,
    TicketExpectation,
    ToolAction,
    EvalCase
)


DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "seed"
)


def read_json(filename):
    path = DATA_DIR / filename

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def read_jsonl(filename):
    path = DATA_DIR / filename

    with path.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def parse_datetime(value):
    if value is None:
        return None

    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def insert_record(db, model, data):

    statement = insert(model).values(**data)

    statement = statement.on_conflict_do_nothing(
        index_elements=[
            column.name
            for column in model.__table__.primary_key.columns
        ]
    )

    result = db.execute(statement)

    return result.rowcount


def load_customers(db):

    records = read_json("customers.json")

    count = 0

    for record in records:

        record["created_at"] = parse_datetime(
            record["created_at"]
        )

        count += insert_record(db, Customer, record)

    print(f"Customers inserted: {count}")


def load_orders(db):

    records = read_json("orders.json")

    count = 0

    date_fields = [
        "placed_at",
        "delivered_at",
        "eligible_return_until"
    ]

    for record in records:

        for field in date_fields:
            record[field] = parse_datetime(
                record.get(field)
            )

        count += insert_record(db, Order, record)

    print(f"Orders inserted: {count}")


def load_tickets(db):

    records = read_json("tickets.json")

    ticket_count = 0
    expectation_count = 0

    for record in records:

        ticket_data = {
            key: value
            for key, value in record.items()
            if not key.startswith("expected_")
        }

        ticket_data["created_at"] = parse_datetime(
            ticket_data["created_at"]
        )

        expectation_data = {
            key: value
            for key, value in record.items()
            if key.startswith("expected_")
        }

        expectation_data["ticket_id"] = record["ticket_id"]

        ticket_count += insert_record(
            db, Ticket, ticket_data
        )

        expectation_count += insert_record(
            db, TicketExpectation, expectation_data
        )

    print(f"Tickets inserted: {ticket_count}")

    print(
        f"Ticket expectations inserted: "
        f"{expectation_count}"
    )


def load_tool_actions(db):

    records = read_json("tool_actions.json")

    count = 0

    for record in records:
        count += insert_record(
            db, ToolAction, record
        )

    print(f"Tool actions inserted: {count}")


def load_eval_cases(db):

    records = read_jsonl("eval_cases.jsonl")

    count = 0

    for record in records:
        count += insert_record(
            db, EvalCase, record
        )

    print(f"Evaluation cases inserted: {count}")


def seed_database():

    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:

        try:

            load_customers(db)

            load_orders(db)

            load_tickets(db)

            load_tool_actions(db)

            load_eval_cases(db)

            db.commit()

            print("\nDatabase seeding completed successfully.")

        except Exception:

            db.rollback()

            print("\nDatabase seeding failed.")

            raise


if __name__ == "__main__":
    seed_database()

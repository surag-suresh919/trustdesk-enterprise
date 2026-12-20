
from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session, joinedload

from app.models.ticket import Ticket


def get_tickets(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    status: str | None = None,
    search: str | None = None
):

    statement = select(Ticket)

    if status:
        statement = statement.where(
            Ticket.status == status
        )

    if search and search.strip():

        keyword = f"%{search.strip()}%"

        statement = statement.where(
            or_(
                Ticket.ticket_id.ilike(keyword),
                Ticket.subject.ilike(keyword),
                Ticket.body.ilike(keyword)
            )
        )

    statement = (
        statement
        .order_by(
            Ticket.created_at.desc(),
            Ticket.ticket_id
        )
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


def get_ticket(
    db: Session,
    ticket_id: str
):

    statement = (
        select(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.order)
        )
        .where(Ticket.ticket_id == ticket_id)
    )

    return db.scalars(statement).first()


def update_ticket_status(
    db: Session,
    ticket: Ticket,
    status: str
):

    ticket.status = status

    db.commit()
    db.refresh(ticket)

    return ticket


def get_ticket_stats(db: Session):

    statement = (
        select(
            Ticket.status,
            func.count(Ticket.ticket_id)
        )
        .group_by(Ticket.status)
    )

    rows = db.execute(statement).all()

    counts = dict(rows)

    return {
        "total": sum(counts.values()),
        "open": counts.get("open", 0),
        "in_progress": counts.get("in_progress", 0),
        "pending": counts.get("pending", 0),
        "resolved": counts.get("resolved", 0),
        "closed": counts.get("closed", 0)
    }

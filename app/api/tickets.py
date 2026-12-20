
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.ticket import (
    TicketResponse,
    TicketDetailResponse,
    TicketStatusUpdate,
    TicketStats
)

from app.services import ticket_service


router = APIRouter(
    prefix="/api/tickets",
    tags=["Tickets"]
)


@router.get(
    "",
    response_model=list[TicketResponse]
)
def list_tickets(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    status: str | None = None,
    search: str | None = Query(default=None, max_length=200),
    db: Session = Depends(get_db)
):

    return ticket_service.get_tickets(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        search=search
    )


@router.get(
    "/stats",
    response_model=TicketStats
)
def get_ticket_stats(
    db: Session = Depends(get_db)
):

    return ticket_service.get_ticket_stats(db)


@router.get(
    "/{ticket_id}",
    response_model=TicketDetailResponse
)
def get_ticket(
    ticket_id: str,
    db: Session = Depends(get_db)
):

    ticket = ticket_service.get_ticket(
        db,
        ticket_id
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


@router.patch(
    "/{ticket_id}/status",
    response_model=TicketResponse
)
def update_ticket_status(
    ticket_id: str,
    data: TicketStatusUpdate,
    db: Session = Depends(get_db)
):

    ticket = ticket_service.get_ticket(
        db,
        ticket_id
    )

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket_service.update_ticket_status(
        db,
        ticket,
        data.status
    )

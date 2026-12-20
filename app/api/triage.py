
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.triage import TriageResponse

from app.services import triage_service


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/triage",
    tags=["AI Triage"]
)


@router.post(
    "/{ticket_id}",
    response_model=TriageResponse
)
def run_triage(
    ticket_id: str,
    db: Session = Depends(get_db)
):

    try:

        result = triage_service.run_triage(
            db,
            ticket_id
        )

    except Exception:

        logger.exception("Ticket triage failed")

        raise HTTPException(
            status_code=500,
            detail="AI triage failed. Check server logs."
        )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return result


@router.get(
    "/{ticket_id}",
    response_model=TriageResponse
)
def get_triage(
    ticket_id: str,
    db: Session = Depends(get_db)
):

    result = triage_service.get_latest_triage(
        db,
        ticket_id
    )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Triage result not found"
        )

    return result

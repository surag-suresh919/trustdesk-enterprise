
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.rag import RAGResponse

from app.services import rag_service


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/rag",
    tags=["RAG Answer Generation"]
)


@router.post(
    "/{ticket_id}",
    response_model=RAGResponse
)
def generate_draft(
    ticket_id: str,
    db: Session = Depends(get_db)
):

    try:

        result = rag_service.generate_rag_draft(
            db,
            ticket_id
        )

    except rag_service.TriageRequiredError as exc:

        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )

    except Exception:

        logger.exception(
            "RAG generation failed"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "RAG generation failed. "
                "Check backend logs."
            )
        )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return result


@router.get(
    "/{ticket_id}",
    response_model=RAGResponse
)
def get_draft(
    ticket_id: str,
    db: Session = Depends(get_db)
):

    result = rag_service.get_latest_draft(
        db,
        ticket_id
    )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Draft not found"
        )

    return result

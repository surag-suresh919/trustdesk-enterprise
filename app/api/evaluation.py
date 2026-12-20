
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.evaluation import EvaluationResponse

from app.services.evaluation_service import (
    run_evaluation,
    get_latest_evaluation,
    get_evaluation_history
)


router = APIRouter(
    prefix="/api/evaluations",
    tags=["AI Evaluation"]
)


@router.post(
    "/run",
    response_model=EvaluationResponse
)
def execute_evaluation(
    db: Session = Depends(get_db)
):

    try:

        return run_evaluation(db)

    except (FileNotFoundError, ValueError) as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )


@router.get(
    "/latest",
    response_model=EvaluationResponse
)
def latest_evaluation(
    db: Session = Depends(get_db)
):

    result = get_latest_evaluation(db)

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="No evaluation runs found"
        )

    return result


@router.get(
    "/history",
    response_model=list[EvaluationResponse]
)
def evaluation_history(
    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),
    db: Session = Depends(get_db)
):

    return get_evaluation_history(
        db,
        limit
    )

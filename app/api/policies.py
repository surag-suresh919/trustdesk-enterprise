
from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.policy import (
    PolicySearchRequest,
    PolicySearchResult
)

from app.services.retrieval_service import (
    retrieve_policies
)


router = APIRouter(
    prefix="/api/policies",
    tags=["Policy Retrieval"]
)


@router.post(
    "/search",
    response_model=list[PolicySearchResult]
)
def search_policies(
    request: PolicySearchRequest,
    db: Session = Depends(get_db)
):

    return retrieve_policies(
        db=db,
        query=request.query,
        top_k=request.top_k
    )



from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.database import (
    initialize_database,
    Base,
    engine
)

# Import model so SQLAlchemy registers its table
from app.models.ticket import Ticket

from app.api.tickets import router as ticket_router
from app.api.triage import router as triage_router
from app.api.policies import router as policy_router
from app.api.rag import router as rag_router
from app.api.evaluation import router as evaluation_router



@asynccontextmanager
async def lifespan(app: FastAPI):

    initialize_database()

    Base.metadata.create_all(bind=engine)

    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered enterprise support platform",
    version="0.1.0",
    lifespan=lifespan
)


app.include_router(ticket_router)
app.include_router(triage_router)
app.include_router(policy_router)
app.include_router(rag_router)
app.include_router(evaluation_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to TrustDesk Enterprise",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}



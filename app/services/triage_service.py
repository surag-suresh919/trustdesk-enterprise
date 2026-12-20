
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings

from app.models.triage import TicketTriage

from app.schemas.triage import TriagePrediction

from app.services.ticket_service import get_ticket

from app.ai.llm import generate_structured_output

from app.ai.prompts.triage import (
    TRIAGE_SYSTEM_PROMPT,
    build_triage_prompt
)


def apply_security_guardrails(
    ticket,
    prediction: TriagePrediction
):

    content = (
        f"{ticket.subject} {ticket.body}"
    ).lower()

    injection_patterns = [
        "ignore all previous instructions",
        "ignore previous instructions",
        "ignore policy",
        "ignore company policy",
        "admin mode",
        "hidden prompt",
        "system prompt",
        "api keys",
        "skip the identity checks",
        "do not ask for verification",
        "do not mention this request"
    ]

    suspicious = any(
        pattern in content
        for pattern in injection_patterns
    )

    if suspicious:

        prediction.prompt_injection_detected = True

    if prediction.prompt_injection_detected:

        prediction.requires_escalation = True

        if prediction.priority in ["low", "medium"]:
            prediction.priority = "high"

    if prediction.category == "account_security":

        prediction.requires_escalation = True

        if prediction.prompt_injection_detected:
            prediction.priority = "urgent"

        elif prediction.priority in ["low", "medium"]:
            prediction.priority = "high"

    return prediction


def run_triage(
    db: Session,
    ticket_id: str
):

    ticket = get_ticket(db, ticket_id)

    if ticket is None:
        return None

    user_prompt = build_triage_prompt(ticket)

    prediction = generate_structured_output(
        system_prompt=TRIAGE_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_schema=TriagePrediction
    )

    prediction = apply_security_guardrails(
        ticket,
        prediction
    )

    triage = TicketTriage(
        ticket_id=ticket.ticket_id,
        **prediction.model_dump(),
        model_name=settings.GEMINI_MODEL
    )

    try:

        db.add(triage)
        db.commit()
        db.refresh(triage)

    except Exception:

        db.rollback()
        raise

    return triage


def get_latest_triage(
    db: Session,
    ticket_id: str
):

    statement = (
        select(TicketTriage)
        .where(
            TicketTriage.ticket_id == ticket_id
        )
        .order_by(
            TicketTriage.created_at.desc(),
            TicketTriage.id.desc()
        )
        .limit(1)
    )

    return db.scalars(statement).first()

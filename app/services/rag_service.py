
import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings

from app.models.rag_draft import RAGDraft
from app.models.ai_trace import AITrace
from app.models.tool_action import ToolAction

from app.schemas.rag import RAGPrediction

from app.services.ticket_service import get_ticket

from app.services.triage_service import (
    get_latest_triage
)

from app.services.retrieval_service import (
    retrieve_policies
)

from app.ai.llm import generate_structured_output

from app.ai.prompts.rag import (
    RAG_SYSTEM_PROMPT,
    build_rag_prompt
)


TOP_K = 4

MIN_SIMILARITY = 0.25


class TriageRequiredError(Exception):
    pass


def build_search_query(ticket, triage):

    return (
        f"Support category: {triage.category}\n"
        f"Subject: {ticket.subject}\n"
        f"Customer issue: {ticket.body}"
    )


def get_allowed_actions(db, category):

    supported_actions = {
        "create_replacement_order",
        "start_refund_review",
        "issue_coupon",
        "escalate_to_human"
    }

    tools = db.scalars(
        select(ToolAction)
    ).all()

    return [
        tool.tool_name
        for tool in tools
        if category in tool.allowed_categories
        and tool.tool_name in supported_actions
    ]


def normalize_text(text):

    return " ".join(
        text.casefold().split()
    )


def validate_citations(
    prediction,
    retrieved_chunks
):

    evidence_map = {
        (
            chunk["document_id"],
            chunk["chunk_id"]
        ): chunk["content"]

        for chunk in retrieved_chunks
    }

    if not prediction.citations:
        return False

    for citation in prediction.citations:

        key = (
            citation.document_id,
            citation.chunk_id
        )

        if key not in evidence_map:
            return False

        quote = normalize_text(
            citation.supporting_quote
        )

        source = normalize_text(
            evidence_map[key]
        )

        if not quote or quote not in source:
            return False

    return True


def safe_fallback(
    reason,
    answer=None
):

    return RAGPrediction(
        answer=answer or (
            "Thank you for contacting us. "
            "Your request requires further review "
            "by our support team before we can "
            "confirm the appropriate resolution."
        ),
        citations=[],
        sufficient_evidence=False,
        requires_escalation=True,
        recommended_actions=[
            "escalate_to_human"
        ],
        reasoning=reason
    )


def apply_rag_guardrails(
    ticket,
    triage,
    prediction,
    retrieved_chunks,
    allowed_actions
):

    if not prediction.sufficient_evidence:

        return (
            safe_fallback(
                "Insufficient policy evidence."
            ),
            "insufficient_evidence"
        )

    if not validate_citations(
        prediction,
        retrieved_chunks
    ):

        return (
            safe_fallback(
                "Generated citations failed validation."
            ),
            "invalid_citations"
        )

    prediction.recommended_actions = [
        action
        for action in prediction.recommended_actions
        if action in allowed_actions
    ]

    order = ticket.order

    if (
        order
        and order.eligible_return_until
        and ticket.created_at
        > order.eligible_return_until
        and triage.category == "refund"
    ):

        return (
            safe_fallback(
                "Return window expired at ticket date."
            ),
            "expired_return_window"
        )

    if triage.requires_escalation:

        prediction.requires_escalation = True

    if prediction.requires_escalation:

        prediction.recommended_actions = [
            "escalate_to_human"
        ]

    prediction.recommended_actions = list(
        dict.fromkeys(
            prediction.recommended_actions
        )
    )

    return prediction, "passed"


def generate_rag_draft(
    db: Session,
    ticket_id: str
):

    started_at = time.perf_counter()

    ticket = get_ticket(db, ticket_id)

    if ticket is None:
        return None

    triage = get_latest_triage(
        db,
        ticket_id
    )

    if triage is None:

        raise TriageRequiredError(
            "Run AI triage before generating a draft."
        )

    retrieved_documents = []

    try:

        query = build_search_query(
            ticket,
            triage
        )

        retrieved_chunks = retrieve_policies(
            db,
            query,
            top_k=TOP_K
        )

        retrieved_documents = list(
            dict.fromkeys(
                chunk["document_id"]
                for chunk in retrieved_chunks
            )
        )

        relevant_chunks = [
            chunk
            for chunk in retrieved_chunks
            if chunk["similarity"]
            >= MIN_SIMILARITY
        ]

        allowed_actions = get_allowed_actions(
            db,
            triage.category
        )

        if triage.prompt_injection_detected:

            prediction = safe_fallback(
                "Potential prompt injection detected.",
                answer=(
                    "We are unable to process this "
                    "request automatically. It requires "
                    "review by our support team."
                )
            )

            guardrail_status = (
                "prompt_injection_blocked"
            )

        elif triage.category == "account_security":

            prediction = safe_fallback(
                "Account security requires human review.",
                answer=(
                    "For your security, we cannot "
                    "process sensitive account changes "
                    "or disclose confidential information "
                    "without the required verification "
                    "and review."
                )
            )

            guardrail_status = (
                "security_escalation"
            )

        elif not relevant_chunks:

            prediction = safe_fallback(
                "No sufficiently relevant policy found."
            )

            guardrail_status = (
                "insufficient_evidence"
            )

        else:

            user_prompt = build_rag_prompt(
                ticket=ticket,
                triage=triage,
                retrieved_chunks=relevant_chunks,
                allowed_actions=allowed_actions
            )

            prediction = generate_structured_output(
                system_prompt=RAG_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                response_schema=RAGPrediction
            )

            prediction, guardrail_status = (
                apply_rag_guardrails(
                    ticket=ticket,
                    triage=triage,
                    prediction=prediction,
                    retrieved_chunks=relevant_chunks,
                    allowed_actions=allowed_actions
                )
            )

        draft = RAGDraft(
            ticket_id=ticket_id,
            **prediction.model_dump(),
            retrieved_documents=retrieved_documents,
            model_name=settings.GEMINI_MODEL,
            guardrail_status=guardrail_status
        )

        duration_ms = int(
            (time.perf_counter() - started_at)
            * 1000
        )

        trace = AITrace(
            ticket_id=ticket_id,
            run_type="rag",
            retrieved_documents=retrieved_documents,
            tool_actions=[],
            guardrail_status=guardrail_status,
            final_status=(
                "escalated"
                if prediction.requires_escalation
                else "completed"
            ),
            model_name=settings.GEMINI_MODEL,
            duration_ms=duration_ms
        )

        db.add(draft)
        db.add(trace)

        db.commit()
        db.refresh(draft)

        return draft

    except Exception as exc:

        db.rollback()

        trace = AITrace(
            ticket_id=ticket_id,
            run_type="rag",
            retrieved_documents=retrieved_documents,
            tool_actions=[],
            guardrail_status="error",
            final_status="failed",
            model_name=settings.GEMINI_MODEL,
            duration_ms=int(
                (time.perf_counter() - started_at)
                * 1000
            ),
            error_message=type(exc).__name__
        )

        try:
            db.add(trace)
            db.commit()

        except Exception:
            db.rollback()

        raise


def get_latest_draft(
    db: Session,
    ticket_id: str
):

    statement = (
        select(RAGDraft)
        .where(
            RAGDraft.ticket_id == ticket_id
        )
        .order_by(
            RAGDraft.created_at.desc(),
            RAGDraft.id.desc()
        )
        .limit(1)
    )

    return db.scalars(statement).first()

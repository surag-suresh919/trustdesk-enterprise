
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict


class CustomerSummary(BaseModel):

    customer_id: str
    name: str
    email: str
    tier: str
    country: str
    verified: bool
    tags: list[str]

    model_config = ConfigDict(from_attributes=True)


class OrderSummary(BaseModel):

    order_id: str
    status: str
    total: Decimal
    currency: str
    payment_status: str
    placed_at: datetime
    delivered_at: datetime | None
    eligible_return_until: datetime | None
    tracking_number: str | None
    items: list[dict]

    model_config = ConfigDict(from_attributes=True)


class TicketResponse(BaseModel):

    ticket_id: str
    customer_id: str
    order_id: str | None
    channel: str
    subject: str
    body: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketDetailResponse(TicketResponse):

    customer: CustomerSummary
    order: OrderSummary | None


class TicketStatusUpdate(BaseModel):

    status: Literal[
        "open",
        "in_progress",
        "pending",
        "resolved",
        "closed"
    ]


class TicketStats(BaseModel):

    total: int
    open: int
    in_progress: int
    pending: int
    resolved: int
    closed: int

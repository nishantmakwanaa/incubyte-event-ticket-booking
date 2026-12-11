from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_serializer


class BookingCreateRequest(BaseModel):
    """Payload to book one or more tickets for an event."""

    model_config = ConfigDict(extra="forbid")

    tickets: StrictInt = Field(ge=1)


class BookingEventSummary(BaseModel):
    """Event metadata embedded in booking responses."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: Decimal

    @field_serializer("price")
    def serialize_price(self, price: Decimal) -> str:
        return f"{price.quantize(Decimal('0.01'))}"


class BookingResponse(BaseModel):
    """Booking record response with snapshotted total price."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    event_id: uuid.UUID
    tickets: int
    total_price: Decimal
    status: Literal["confirmed", "cancelled"]
    created_at: datetime
    cancelled_at: datetime | None
    event: BookingEventSummary

    @field_serializer("total_price")
    def serialize_total_price(self, total_price: Decimal) -> str:
        return f"{total_price.quantize(Decimal('0.01'))}"

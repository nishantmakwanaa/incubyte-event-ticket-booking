from __future__ import annotations

import uuid
from datetime import UTC, datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    field_serializer,
    field_validator,
)


def _require_non_blank(value: str, field_name: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} cannot be blank")
    return stripped


def _require_aware_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("starts_at must include a timezone offset or 'Z'")
    return value.astimezone(UTC)


class EventPayload(BaseModel):
    """Shared validated fields for creating or updating an event."""

    model_config = ConfigDict(extra="forbid")

    code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    starts_at: datetime
    price: Decimal = Field(ge=Decimal("0.00"), max_digits=10, decimal_places=2)
    available_seats: StrictInt = Field(ge=0)

    @field_validator("code")
    @classmethod
    def clean_code(cls, value: str) -> str:
        return _require_non_blank(value, "code")

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return _require_non_blank(value, "name")

    @field_validator("venue")
    @classmethod
    def clean_venue(cls, value: str) -> str:
        return _require_non_blank(value, "venue")

    @field_validator("category")
    @classmethod
    def clean_category(cls, value: str) -> str:
        return _require_non_blank(value, "category")

    @field_validator("starts_at")
    @classmethod
    def validate_starts_at(cls, value: datetime) -> datetime:
        return _require_aware_utc(value)


class EventCreateRequest(EventPayload):
    """Payload to create an event."""


class EventUpdateRequest(EventPayload):
    """Payload to update an event."""


class AddSeatsRequest(BaseModel):
    """Payload to increment an event's available seat count."""

    model_config = ConfigDict(extra="forbid")

    seats: StrictInt = Field(ge=1)


class EventResponse(BaseModel):
    """Public event projection."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: Decimal
    available_seats: int
    created_at: datetime
    updated_at: datetime

    @field_serializer("price")
    def serialize_price(self, price: Decimal) -> str:
        return f"{price.quantize(Decimal('0.01'))}"

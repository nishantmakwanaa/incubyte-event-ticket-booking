from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Query, status

from app.dependencies.auth import AdminUser, DbSession
from app.schemas.event import (
    AddSeatsRequest,
    EventCreateRequest,
    EventResponse,
    EventUpdateRequest,
)
from app.services import event_service

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreateRequest,
    db: DbSession,
    _admin: AdminUser,
) -> EventResponse:
    """Create a new event (admin only)."""
    event = event_service.create_event(db, payload)
    return EventResponse.model_validate(event)


@router.get("", response_model=list[EventResponse])
def list_events(db: DbSession) -> list[EventResponse]:
    """List upcoming events ordered chronologically."""
    return [EventResponse.model_validate(ev) for ev in event_service.list_upcoming_events(db)]


@router.get("/manage", response_model=list[EventResponse])
def list_all_events_admin(db: DbSession, _admin: AdminUser) -> list[EventResponse]:
    """List all events including past ones for admin management."""
    return [EventResponse.model_validate(ev) for ev in event_service.list_all_events(db)]


@router.get("/search", response_model=list[EventResponse])
def search_events(
    db: DbSession,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    min_price: Annotated[Decimal | None, Query(ge=0)] = None,
    max_price: Annotated[Decimal | None, Query(ge=0)] = None,
    q: str | None = None,
) -> list[EventResponse]:
    """Search upcoming events by name, venue, category, date range, or price range."""
    events = event_service.search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
        q=q,
    )
    return [EventResponse.model_validate(ev) for ev in events]


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: uuid.UUID, db: DbSession) -> EventResponse:
    """Retrieve a single event by ID."""
    return EventResponse.model_validate(event_service.get_event_or_404(db, event_id))


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: uuid.UUID,
    payload: EventUpdateRequest,
    db: DbSession,
    _admin: AdminUser,
) -> EventResponse:
    """Update an existing event (admin only)."""
    event = event_service.update_event(db, event_id, payload)
    return EventResponse.model_validate(event)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: uuid.UUID,
    db: DbSession,
    _admin: AdminUser,
) -> None:
    """Delete an event and cascade its bookings (admin only)."""
    event_service.delete_event(db, event_id)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_seats(
    event_id: uuid.UUID,
    payload: AddSeatsRequest,
    db: DbSession,
    _admin: AdminUser,
) -> EventResponse:
    """Add seats to an event atomically (admin only)."""
    event = event_service.add_event_seats(db, event_id, payload.seats)
    return EventResponse.model_validate(event)

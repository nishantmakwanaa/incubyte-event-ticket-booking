from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, time
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventCreateRequest, EventUpdateRequest


def _parse_bound_datetime(raw: str, *, is_end: bool) -> datetime:
    """Parse either YYYY-MM-DD or timezone-aware ISO datetime into UTC."""
    raw = raw.strip()
    if len(raw) == 10:
        try:
            parsed_date = date.fromisoformat(raw)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Invalid date format: '{raw}'",
            ) from exc
        bound_time = time(23, 59, 59, 999999) if is_end else time(0, 0, 0)
        return datetime.combine(parsed_date, bound_time, tzinfo=UTC)

    try:
        parsed_dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Invalid datetime format: '{raw}'",
        ) from exc

    if parsed_dt.tzinfo is None:
        return parsed_dt.replace(tzinfo=UTC)
    return parsed_dt.astimezone(UTC)


def create_event(db: Session, payload: EventCreateRequest) -> Event:
    """Create a new event while enforcing unique event code."""
    existing = db.scalar(select(Event).where(Event.code == payload.code))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Event code '{payload.code}' already exists",
        )

    event = Event(**payload.model_dump())
    db.add(event)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Event code '{payload.code}' already exists",
        ) from exc

    db.refresh(event)
    return event


def list_upcoming_events(db: Session) -> list[Event]:
    """Return all events starting in the future ordered chronologically."""
    now = datetime.now(UTC)
    stmt = select(Event).where(Event.starts_at > now).order_by(Event.starts_at.asc())
    return list(db.scalars(stmt).all())


def list_all_events(db: Session) -> list[Event]:
    """Return all events for administrative management ordered chronologically."""
    stmt = select(Event).order_by(Event.starts_at.asc())
    return list(db.scalars(stmt).all())


def get_event_or_404(db: Session, event_id: uuid.UUID) -> Event:
    """Fetch an event by ID or raise 404."""
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return event


def search_events(
    db: Session,
    *,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    q: str | None = None,
) -> list[Event]:
    """Search upcoming events using optional filter criteria."""
    parsed_start = _parse_bound_datetime(start_date, is_end=False) if start_date else None
    parsed_end = _parse_bound_datetime(end_date, is_end=True) if end_date else None

    if parsed_start and parsed_end and parsed_start > parsed_end:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="start_date cannot be after end_date",
        )
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="min_price cannot exceed max_price",
        )

    now = datetime.now(UTC)
    stmt = select(Event).where(Event.starts_at > now)

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Event.name.ilike(pattern),
                Event.venue.ilike(pattern),
                Event.category.ilike(pattern),
                Event.code.ilike(pattern),
            )
        )
    if name and name.strip():
        stmt = stmt.where(Event.name.ilike(f"%{name.strip()}%"))
    if venue and venue.strip():
        stmt = stmt.where(Event.venue.ilike(f"%{venue.strip()}%"))
    if category and category.strip():
        stmt = stmt.where(Event.category.ilike(f"%{category.strip()}%"))
    if parsed_start is not None:
        stmt = stmt.where(Event.starts_at >= parsed_start)
    if parsed_end is not None:
        stmt = stmt.where(Event.starts_at <= parsed_end)
    if min_price is not None:
        stmt = stmt.where(Event.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Event.price <= max_price)

    return list(db.scalars(stmt.order_by(Event.starts_at.asc())).all())


def update_event(db: Session, event_id: uuid.UUID, payload: EventUpdateRequest) -> Event:
    """Update an existing event while enforcing unique event code."""
    event = get_event_or_404(db, event_id)

    conflict = db.scalar(
        select(Event).where(Event.code == payload.code, Event.id != event_id)
    )
    if conflict is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Event code '{payload.code}' already exists",
        )

    for field, value in payload.model_dump().items():
        setattr(event, field, value)
    event.updated_at = datetime.now(UTC)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Event code '{payload.code}' already exists",
        ) from exc

    db.refresh(event)
    return event


def delete_event(db: Session, event_id: uuid.UUID) -> None:
    """Delete an event (and cascade its bookings per architecture decision)."""
    event = get_event_or_404(db, event_id)
    db.delete(event)
    db.commit()


def add_event_seats(db: Session, event_id: uuid.UUID, seats: int) -> Event:
    """Atomically increment an event's available seats under a row lock."""
    stmt = select(Event).where(Event.id == event_id).with_for_update()
    event = db.scalar(stmt)
    if event is None:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    event.available_seats += seats
    event.updated_at = datetime.now(UTC)
    db.commit()
    db.refresh(event)
    return event

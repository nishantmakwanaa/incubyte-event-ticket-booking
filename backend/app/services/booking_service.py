from __future__ import annotations

import uuid
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking
from app.models.event import Event


class BookingError(Exception):
    """Domain error raised for invalid booking or cancellation transitions."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def create_booking(
    db: Session,
    *,
    user_id: uuid.UUID,
    event_id: uuid.UUID,
    tickets: int,
) -> Booking:
    """Atomically book tickets under a PostgreSQL row lock on the event."""
    if tickets < 1:
        raise BookingError(422, "Ticket count must be at least 1")

    now = datetime.now(UTC)
    event = db.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if event is None:
        db.rollback()
        raise BookingError(404, "Event not found")

    if event.starts_at <= now:
        db.rollback()
        raise BookingError(409, "Cannot book tickets for an event that has already started")

    if event.available_seats < tickets:
        db.rollback()
        raise BookingError(409, "Not enough seats available for this booking")

    event.available_seats -= tickets
    event.updated_at = now
    total_price = (event.price * tickets).quantize(Decimal("0.01"))

    booking = Booking(
        user_id=user_id,
        event_id=event.id,
        tickets=tickets,
        total_price=total_price,
        status="confirmed",
        created_at=now,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    # Touch event relation before closing session so summary is eagerly populated
    _ = booking.event
    return booking


def list_user_bookings(db: Session, *, user_id: uuid.UUID) -> list[Booking]:
    """List all bookings owned by the given user, newest first."""
    stmt = (
        select(Booking)
        .options(joinedload(Booking.event))
        .where(Booking.user_id == user_id)
        .order_by(Booking.created_at.desc())
    )
    return list(db.scalars(stmt).all())


def cancel_booking(
    db: Session,
    *,
    user_id: uuid.UUID,
    booking_id: uuid.UUID,
) -> Booking:
    """Cancel a confirmed booking once before event start and restore its seats."""
    now = datetime.now(UTC)
    booking = db.scalar(select(Booking).where(Booking.id == booking_id).with_for_update())
    if booking is None:
        db.rollback()
        raise BookingError(404, "Booking not found")

    if booking.user_id != user_id:
        db.rollback()
        raise BookingError(403, "You can only cancel your own bookings")

    if booking.status != "confirmed":
        db.rollback()
        raise BookingError(409, "Booking is already cancelled")

    event = db.scalar(select(Event).where(Event.id == booking.event_id).with_for_update())
    if event is None:
        db.rollback()
        raise BookingError(404, "Associated event not found")

    if event.starts_at <= now:
        db.rollback()
        raise BookingError(409, "Cannot cancel a booking after the event has started")

    booking.status = "cancelled"
    booking.cancelled_at = now
    event.available_seats += booking.tickets
    event.updated_at = now

    db.commit()
    db.refresh(booking)
    _ = booking.event
    return booking

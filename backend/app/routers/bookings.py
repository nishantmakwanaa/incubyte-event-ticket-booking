from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, status

from app.dependencies.auth import CurrentUser, DbSession
from app.schemas.booking import BookingCreateRequest, BookingResponse
from app.services import booking_service
from app.services.booking_service import BookingError

router = APIRouter(tags=["bookings"])


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: uuid.UUID,
    payload: BookingCreateRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> BookingResponse:
    """Book one or more tickets for an upcoming event."""
    try:
        booking = booking_service.create_booking(
            db,
            user_id=current_user.id,
            event_id=event_id,
            tickets=payload.tickets,
        )
    except BookingError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return BookingResponse.model_validate(booking)


@router.get("/bookings/me", response_model=list[BookingResponse])
def get_my_bookings(db: DbSession, current_user: CurrentUser) -> list[BookingResponse]:
    """List bookings owned by the authenticated user."""
    bookings = booking_service.list_user_bookings(db, user_id=current_user.id)
    return [BookingResponse.model_validate(b) for b in bookings]


@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_my_booking(
    booking_id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> BookingResponse:
    """Cancel a confirmed booking owned by the authenticated user before event start."""
    try:
        booking = booking_service.cancel_booking(
            db,
            user_id=current_user.id,
            booking_id=booking_id,
        )
    except BookingError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return BookingResponse.model_validate(booking)

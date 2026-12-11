from __future__ import annotations

import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.core.security import create_access_token, hash_password
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.services.booking_service import BookingError, cancel_booking, create_booking


def _create_user(db: Session, *, email: str, role: str = "user") -> tuple[User, str]:
    user = User(
        name=email.split("@")[0].title(),
        email=email,
        password_hash=hash_password("Password123!"),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user, create_access_token(subject=str(user.id), role=user.role)


def _create_event(
    db: Session,
    *,
    code: str = "BOOK-001",
    starts_at: datetime | None = None,
    price: Decimal = Decimal("49.99"),
    available_seats: int = 10,
) -> Event:
    event = Event(
        code=code,
        name="TDD Live Conf",
        venue="Grand Auditorium",
        category="Tech",
        starts_at=starts_at or (datetime.now(UTC) + timedelta(days=5)),
        price=price,
        available_seats=available_seats,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def test_booking_requires_authentication(client: TestClient, db_session: Session) -> None:
    event = _create_event(db_session)
    resp = client.post(f"/api/events/{event.id}/book", json={"tickets": 1})
    assert resp.status_code == 401


def test_book_tickets_validates_quantity_seats_and_past_events_without_mutating_seats(
    client: TestClient, db_session: Session
) -> None:
    _, token = _create_user(db_session, email="buyer@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    future_event = _create_event(db_session, code="FUT-BOOK", available_seats=3)
    past_event = _create_event(
        db_session,
        code="PAST-BOOK",
        starts_at=datetime.now(UTC) - timedelta(hours=2),
        available_seats=5,
    )

    for bad_qty in (0, -2, 1.5, True, "two"):
        resp = client.post(
            f"/api/events/{future_event.id}/book",
            json={"tickets": bad_qty},
            headers=headers,
        )
        assert resp.status_code == 422

    # Exceeding available seats
    too_many = client.post(
        f"/api/events/{future_event.id}/book",
        json={"tickets": 4},
        headers=headers,
    )
    assert too_many.status_code == 409

    # Past event cannot be booked
    past_resp = client.post(
        f"/api/events/{past_event.id}/book",
        json={"tickets": 1},
        headers=headers,
    )
    assert past_resp.status_code == 409

    db_session.expire_all()
    refreshed_future = db_session.get(Event, future_event.id)
    refreshed_past = db_session.get(Event, past_event.id)
    assert refreshed_future is not None and refreshed_future.available_seats == 3
    assert refreshed_past is not None and refreshed_past.available_seats == 5


def test_successful_booking_snapshots_total_price_when_event_price_later_changes(
    client: TestClient, db_session: Session
) -> None:
    user, user_token = _create_user(db_session, email="snap@example.com")
    _, admin_token = _create_user(db_session, email="admin@example.com", role="admin")
    event = _create_event(
        db_session,
        code="SNAP-1",
        price=Decimal("40.00"),
        available_seats=10,
    )

    book_resp = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 3},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert book_resp.status_code == 201
    booking_data = book_resp.json()
    assert booking_data["user_id"] == str(user.id)
    assert booking_data["event_id"] == str(event.id)
    assert booking_data["tickets"] == 3
    assert booking_data["total_price"] == "120.00"
    assert booking_data["status"] == "confirmed"
    assert booking_data["created_at"] is not None

    # Admin updates event ticket price later
    update_resp = client.put(
        f"/api/events/{event.id}",
        json={
            "code": event.code,
            "name": event.name,
            "venue": event.venue,
            "category": event.category,
            "starts_at": event.starts_at.isoformat(),
            "price": "95.00",
            "available_seats": 7,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert update_resp.status_code == 200

    # My Bookings must still show the original 120.00 snapshot
    my_bookings = client.get(
        "/api/bookings/me",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert my_bookings.status_code == 200
    items = my_bookings.json()
    assert len(items) == 1
    assert items[0]["total_price"] == "120.00"


def test_user_only_sees_own_bookings_and_cannot_cancel_others(
    client: TestClient, db_session: Session
) -> None:
    _, alice_token = _create_user(db_session, email="alice@example.com")
    _, bob_token = _create_user(db_session, email="bob@example.com")
    _, admin_token = _create_user(db_session, email="admin@example.com", role="admin")
    event = _create_event(db_session, code="OWN-1", available_seats=10)

    alice_book = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {alice_token}"},
    )
    assert alice_book.status_code == 201
    booking_id = alice_book.json()["id"]

    # Bob sees empty bookings
    bob_list = client.get("/api/bookings/me", headers={"Authorization": f"Bearer {bob_token}"})
    assert bob_list.status_code == 200
    assert bob_list.json() == []

    # Neither Bob nor Admin can cancel Alice's booking
    assert (
        client.post(
            f"/api/bookings/{booking_id}/cancel",
            headers={"Authorization": f"Bearer {bob_token}"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/bookings/{booking_id}/cancel",
            headers={"Authorization": f"Bearer {admin_token}"},
        ).status_code
        == 403
    )


def test_cancel_booking_restores_seats_once_and_blocks_past_or_double_cancel(
    client: TestClient, db_session: Session
) -> None:
    _, token = _create_user(db_session, email="cancel@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    event = _create_event(db_session, code="CAN-1", available_seats=8)

    booked = client.post(f"/api/events/{event.id}/book", json={"tickets": 3}, headers=headers)
    assert booked.status_code == 201
    booking_id = booked.json()["id"]

    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 5  # type: ignore[union-attr]

    # First cancel succeeds and restores 3 seats
    first_cancel = client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)
    assert first_cancel.status_code == 200
    assert first_cancel.json()["status"] == "cancelled"
    assert first_cancel.json()["cancelled_at"] is not None

    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 8  # type: ignore[union-attr]

    # Second cancel fails and does NOT restore seats again
    second_cancel = client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)
    assert second_cancel.status_code == 409

    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 8  # type: ignore[union-attr]

    # Booking for an event that later enters the past cannot be cancelled
    booked_two = client.post(f"/api/events/{event.id}/book", json={"tickets": 2}, headers=headers)
    assert booked_two.status_code == 201
    booking_two_id = booked_two.json()["id"]

    ev_row = db_session.get(Event, event.id)
    assert ev_row is not None
    ev_row.starts_at = datetime.now(UTC) - timedelta(minutes=1)
    db_session.commit()

    late_cancel = client.post(f"/api/bookings/{booking_two_id}/cancel", headers=headers)
    assert late_cancel.status_code == 409
    db_session.expire_all()
    assert db_session.get(Event, event.id).available_seats == 6  # type: ignore[union-attr]


def test_concurrent_bookings_on_postgresql_never_oversell(
    db_session: Session, session_factory: sessionmaker[Session]
) -> None:
    event = _create_event(db_session, code="CONC-BOOK", available_seats=3)
    users = [_create_user(db_session, email=f"conc{i}@example.com")[0] for i in range(8)]
    barrier = threading.Barrier(len(users))

    def attempt_book(user_id: uuid.UUID) -> str:
        barrier.wait(timeout=10)
        with session_factory() as thread_db:
            try:
                create_booking(thread_db, user_id=user_id, event_id=event.id, tickets=1)
                return "ok"
            except BookingError:
                return "rejected"

    with ThreadPoolExecutor(max_workers=len(users)) as pool:
        outcomes = list(pool.map(attempt_book, [u.id for u in users]))

    assert outcomes.count("ok") == 3
    assert outcomes.count("rejected") == 5

    db_session.expire_all()
    refreshed = db_session.get(Event, event.id)
    assert refreshed is not None and refreshed.available_seats == 0
    confirmed = db_session.scalars(
        select(Booking).where(Booking.event_id == event.id, Booking.status == "confirmed")
    ).all()
    assert sum(b.tickets for b in confirmed) == 3


def test_concurrent_cancellations_on_postgresql_restore_seats_exactly_once(
    db_session: Session, session_factory: sessionmaker[Session]
) -> None:
    user, _ = _create_user(db_session, email="conccancel@example.com")
    event = _create_event(db_session, code="CONC-CANCEL", available_seats=5)
    booking = create_booking(db_session, user_id=user.id, event_id=event.id, tickets=2)

    workers = 6
    barrier = threading.Barrier(workers)

    def attempt_cancel(_: int) -> str:
        barrier.wait(timeout=10)
        with session_factory() as thread_db:
            try:
                cancel_booking(thread_db, user_id=user.id, booking_id=booking.id)
                return "ok"
            except BookingError:
                return "rejected"

    with ThreadPoolExecutor(max_workers=workers) as pool:
        outcomes = list(pool.map(attempt_cancel, range(workers)))

    assert outcomes.count("ok") == 1
    assert outcomes.count("rejected") == workers - 1

    db_session.expire_all()
    refreshed = db_session.get(Event, event.id)
    assert refreshed is not None and refreshed.available_seats == 5


def test_deleting_event_cascades_associated_bookings(
    client: TestClient, db_session: Session
) -> None:
    _, user_token = _create_user(db_session, email="cascadeuser@example.com")
    _, admin_token = _create_user(db_session, email="cascadeadmin@example.com", role="admin")
    event = _create_event(db_session, code="CAS-1", available_seats=5)
    event_id = event.id

    booked = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert booked.status_code == 201
    booking_id = uuid.UUID(booked.json()["id"])

    deleted = client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deleted.status_code == 204

    db_session.expire_all()
    assert db_session.get(Event, event_id) is None
    assert db_session.get(Booking, booking_id) is None

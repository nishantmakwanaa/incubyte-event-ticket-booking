from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password
from app.models.event import Event
from app.models.user import User


def _create_user_and_token(db: Session, *, email: str, role: str) -> str:
    user = User(
        name=email.split("@")[0].title(),
        email=email,
        password_hash=hash_password("Password123!"),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return create_access_token(subject=str(user.id), role=user.role)


def _future_iso(days: int = 7) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).replace(microsecond=0).isoformat()


def test_only_admin_can_create_update_delete_and_add_seats(
    client: TestClient, db_session: Session
) -> None:
    user_token = _create_user_and_token(db_session, email="user@example.com", role="user")
    admin_token = _create_user_and_token(db_session, email="admin@example.com", role="admin")

    payload = {
        "code": "CONF-2027-01",
        "name": "Craftsmanship Summit",
        "venue": "Bengaluru Convention Center",
        "category": "Conference",
        "starts_at": _future_iso(10),
        "price": "149.50",
        "available_seats": 100,
    }

    # Unauthenticated and normal user rejected
    assert client.post("/api/events", json=payload).status_code == 401
    assert (
        client.post(
            "/api/events",
            json=payload,
            headers={"Authorization": f"Bearer {user_token}"},
        ).status_code
        == 403
    )

    # Admin creates event
    created = client.post(
        "/api/events",
        json=payload,
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert created.status_code == 201
    event_data = created.json()
    event_id = event_data["id"]
    assert event_data["code"] == "CONF-2027-01"
    assert event_data["price"] == "149.50"
    assert event_data["available_seats"] == 100

    # Normal user cannot update, add seats, or delete
    assert (
        client.put(
            f"/api/events/{event_id}",
            json={**payload, "name": "Hacked"},
            headers={"Authorization": f"Bearer {user_token}"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/events/{event_id}/add-seats",
            json={"seats": 10},
            headers={"Authorization": f"Bearer {user_token}"},
        ).status_code
        == 403
    )
    assert (
        client.delete(
            f"/api/events/{event_id}",
            headers={"Authorization": f"Bearer {user_token}"},
        ).status_code
        == 403
    )

    # Admin updates event
    updated = client.put(
        f"/api/events/{event_id}",
        json={**payload, "name": "Craftsmanship Summit 2027", "price": "199.00"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Craftsmanship Summit 2027"
    assert updated.json()["price"] == "199.00"

    # Admin adds seats
    added = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 25},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert added.status_code == 200
    assert added.json()["available_seats"] == 125

    # Admin deletes event
    deleted = client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deleted.status_code == 204
    assert client.get(f"/api/events/{event_id}").status_code == 404


def test_duplicate_event_code_rejected_on_create_and_update(
    client: TestClient, db_session: Session
) -> None:
    admin_token = _create_user_and_token(db_session, email="admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}

    event_one = {
        "code": "MUSIC-001",
        "name": "Indie Night",
        "venue": "Mumbai Arena",
        "category": "Music",
        "starts_at": _future_iso(5),
        "price": "50.00",
        "available_seats": 50,
    }
    event_two = {
        "code": "MUSIC-002",
        "name": "Jazz Evening",
        "venue": "Pune Hall",
        "category": "Music",
        "starts_at": _future_iso(6),
        "price": "75.00",
        "available_seats": 40,
    }

    r1 = client.post("/api/events", json=event_one, headers=headers)
    r2 = client.post("/api/events", json=event_two, headers=headers)
    assert r1.status_code == 201
    assert r2.status_code == 201
    event_two_id = r2.json()["id"]

    # Duplicate code on create
    dup_create = client.post("/api/events", json=event_one, headers=headers)
    assert dup_create.status_code == 409

    # Duplicate code on update
    dup_update = client.put(
        f"/api/events/{event_two_id}",
        json={**event_two, "code": "MUSIC-001"},
        headers=headers,
    )
    assert dup_update.status_code == 409


def test_event_validation_rejects_invalid_prices_seats_and_dates(
    client: TestClient, db_session: Session
) -> None:
    admin_token = _create_user_and_token(db_session, email="admin@example.com", role="admin")
    headers = {"Authorization": f"Bearer {admin_token}"}

    base = {
        "code": "VAL-001",
        "name": "Validation Event",
        "venue": "Main Hall",
        "category": "Tech",
        "starts_at": _future_iso(5),
        "price": "25.00",
        "available_seats": 10,
    }

    neg_price = client.post("/api/events", json={**base, "price": "-1.00"}, headers=headers)
    assert neg_price.status_code == 422
    neg_seats = client.post(
        "/api/events", json={**base, "available_seats": -5}, headers=headers
    )
    assert neg_seats.status_code == 422
    assert (
        client.post(
            "/api/events",
            json={**base, "starts_at": "2027-05-01T10:00:00"},
            headers=headers,
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/events",
            json={**base, "starts_at": "not-a-date"},
            headers=headers,
        ).status_code
        == 422
    )

    created = client.post("/api/events", json=base, headers=headers)
    assert created.status_code == 201
    event_id = created.json()["id"]

    for bad_seats in (0, -3, 2.5, True):
        resp = client.post(
            f"/api/events/{event_id}/add-seats",
            json={"seats": bad_seats},
            headers=headers,
        )
        assert resp.status_code == 422


def test_list_upcoming_events_excludes_past_and_sorts_by_start_time(
    client: TestClient, db_session: Session
) -> None:
    now = datetime.now(UTC)
    past = Event(
        code="PAST-1",
        name="Past Meetup",
        venue="Old Venue",
        category="Tech",
        starts_at=now - timedelta(days=2),
        price=Decimal("20.00"),
        available_seats=10,
    )
    later = Event(
        code="FUT-2",
        name="Later Conf",
        venue="Hall B",
        category="Tech",
        starts_at=now + timedelta(days=10),
        price=Decimal("100.00"),
        available_seats=30,
    )
    sooner = Event(
        code="FUT-1",
        name="Sooner Workshop",
        venue="Hall A",
        category="Workshop",
        starts_at=now + timedelta(days=3),
        price=Decimal("40.00"),
        available_seats=20,
    )
    db_session.add_all([past, later, sooner])
    db_session.commit()

    resp = client.get("/api/events")
    assert resp.status_code == 200
    items = resp.json()
    assert [item["code"] for item in items] == ["FUT-1", "FUT-2"]


def test_search_events_supports_all_filters_and_validates_ranges(
    client: TestClient, db_session: Session
) -> None:
    now = datetime.now(UTC)
    db_session.add_all(
        [
            Event(
                code="SRCH-1",
                name="Python AI Conf",
                venue="Bengaluru Tech Park",
                category="Tech",
                starts_at=now + timedelta(days=5),
                price=Decimal("120.00"),
                available_seats=50,
            ),
            Event(
                code="SRCH-2",
                name="Jazz Acoustic Live",
                venue="Mumbai Opera House",
                category="Music",
                starts_at=now + timedelta(days=12),
                price=Decimal("65.00"),
                available_seats=80,
            ),
            Event(
                code="SRCH-3",
                name="Clean Code Workshop",
                venue="Bengaluru Loft",
                category="Tech",
                starts_at=now + timedelta(days=20),
                price=Decimal("45.00"),
                available_seats=25,
            ),
            Event(
                code="SRCH-PAST",
                name="Python Old Conf",
                venue="Bengaluru Tech Park",
                category="Tech",
                starts_at=now - timedelta(days=3),
                price=Decimal("50.00"),
                available_seats=10,
            ),
        ]
    )
    db_session.commit()

    # Name filter
    by_name = client.get("/api/events/search", params={"name": "python"})
    assert by_name.status_code == 200
    assert [e["code"] for e in by_name.json()] == ["SRCH-1"]

    # Venue + category combined
    by_venue_cat = client.get(
        "/api/events/search", params={"venue": "bengaluru", "category": "tech"}
    )
    assert by_venue_cat.status_code == 200
    assert [e["code"] for e in by_venue_cat.json()] == ["SRCH-1", "SRCH-3"]

    # Price range
    by_price = client.get(
        "/api/events/search", params={"min_price": "40.00", "max_price": "70.00"}
    )
    assert by_price.status_code == 200
    assert [e["code"] for e in by_price.json()] == ["SRCH-2", "SRCH-3"]

    # Date range (YYYY-MM-DD)
    start_d = (now + timedelta(days=4)).date().isoformat()
    end_d = (now + timedelta(days=14)).date().isoformat()
    by_date = client.get(
        "/api/events/search", params={"start_date": start_d, "end_date": end_d}
    )
    assert by_date.status_code == 200
    assert [e["code"] for e in by_date.json()] == ["SRCH-1", "SRCH-2"]

    # Inverted ranges rejected
    bad_price = client.get(
        "/api/events/search", params={"min_price": "100.00", "max_price": "20.00"}
    )
    assert bad_price.status_code == 422

    bad_dates = client.get(
        "/api/events/search", params={"start_date": end_d, "end_date": start_d}
    )
    assert bad_dates.status_code == 422

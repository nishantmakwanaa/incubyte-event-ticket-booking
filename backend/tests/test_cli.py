from __future__ import annotations

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cli import bootstrap_admin, seed_demo_events
from app.core.security import verify_password
from app.models.event import Event
from app.models.user import User


def test_bootstrap_admin_creates_and_is_idempotent(
    db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ADMIN_NAME", "Lead Admin")
    monkeypatch.setenv("ADMIN_EMAIL", "Admin.Boot@Example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "BootstrapAdmin123!")

    created = bootstrap_admin(db_session)
    assert created.email == "admin.boot@example.com"
    assert created.role == "admin"
    assert verify_password("BootstrapAdmin123!", created.password_hash)

    # Re-running should update/keep single admin without duplicating
    monkeypatch.setenv("ADMIN_PASSWORD", "UpdatedAdmin456!")
    updated = bootstrap_admin(db_session)
    assert updated.id == created.id
    assert verify_password("UpdatedAdmin456!", updated.password_hash)

    admins = db_session.scalars(select(User).where(User.email == "admin.boot@example.com")).all()
    assert len(admins) == 1


def test_seed_demo_events_is_idempotent_and_creates_future_events(db_session: Session) -> None:
    created_first = seed_demo_events(db_session)
    assert len(created_first) >= 6
    assert all(ev.available_seats > 0 for ev in created_first)

    created_second = seed_demo_events(db_session)
    assert created_second == []
    total = db_session.scalars(select(Event)).all()
    assert len(total) == len(created_first)

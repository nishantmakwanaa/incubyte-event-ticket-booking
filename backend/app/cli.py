from __future__ import annotations

import argparse
import os
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ROOT_ENV_PATH
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.event import Event
from app.models.user import User


def _load_env() -> None:
    if ROOT_ENV_PATH.exists():
        load_dotenv(ROOT_ENV_PATH, override=False)


def bootstrap_admin(db: Session) -> User:
    """Create or update the admin user configured via environment variables."""
    _load_env()

    name = os.getenv("ADMIN_NAME", "System Admin").strip() or "System Admin"
    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "")

    if not email or "@" not in email:
        raise ValueError("ADMIN_EMAIL environment variable must be a valid email address")
    if len(password) < 8:
        raise ValueError("ADMIN_PASSWORD environment variable must be at least 8 characters")

    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role="admin",
        )
        db.add(user)
    else:
        user.name = name
        user.password_hash = hash_password(password)
        user.role = "admin"

    db.commit()
    db.refresh(user)
    return user


def seed_demo_events(db: Session) -> list[Event]:
    """Idempotently seed realistic upcoming events for local development and demos."""
    now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    catalog = [
        {
            "code": "INC-CRAFT-2027",
            "name": "Software Craftsmanship Summit",
            "venue": "Bengaluru International Convention Centre",
            "category": "Conference",
            "starts_at": now + timedelta(days=12, hours=9),
            "price": Decimal("149.00"),
            "available_seats": 120,
        },
        {
            "code": "TDD-WORK-2027",
            "name": "Hands-On TDD & Clean Architecture Workshop",
            "venue": "Pune Innovation Hub",
            "category": "Workshop",
            "starts_at": now + timedelta(days=18, hours=10),
            "price": Decimal("79.50"),
            "available_seats": 40,
        },
        {
            "code": "INDIE-NIGHT-01",
            "name": "Indie Acoustic Sunset Sessions",
            "venue": "Mumbai Amphitheatre",
            "category": "Music",
            "starts_at": now + timedelta(days=7, hours=19),
            "price": Decimal("45.00"),
            "available_seats": 180,
        },
        {
            "code": "PY-CONF-IN",
            "name": "FastAPI & Distributed Systems Forum",
            "venue": "Hyderabad Cyber Towers",
            "category": "Tech",
            "starts_at": now + timedelta(days=25, hours=9),
            "price": Decimal("99.00"),
            "available_seats": 90,
        },
        {
            "code": "DESIGN-UI-27",
            "name": "Accessible Design Systems Live",
            "venue": "Delhi Habitat Centre",
            "category": "Design",
            "starts_at": now + timedelta(days=30, hours=11),
            "price": Decimal("55.00"),
            "available_seats": 65,
        },
        {
            "code": "COMEDY-BLR-09",
            "name": "Late Night Standup Collective",
            "venue": "Bengaluru Comedy Club",
            "category": "Comedy",
            "starts_at": now + timedelta(days=5, hours=20),
            "price": Decimal("29.00"),
            "available_seats": 15,
        },
    ]

    existing_codes = set(db.scalars(select(Event.code)).all())
    created: list[Event] = []
    for item in catalog:
        if item["code"] in existing_codes:
            continue
        event = Event(**item)
        db.add(event)
        created.append(event)

    if created:
        db.commit()
        for event in created:
            db.refresh(event)
    return created


def main() -> None:
    """CLI entrypoint for backend administrative tasks."""
    parser = argparse.ArgumentParser(description="Event Ticket Booking backend CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("seed-admin", help="Bootstrap admin user from environment variables")
    subparsers.add_parser("seed-demo", help="Seed realistic upcoming demo events")

    args = parser.parse_args()
    with SessionLocal() as db:
        if args.command == "seed-admin":
            admin = bootstrap_admin(db)
            print(f"Bootstrapped admin user: {admin.email} (id={admin.id})")
        elif args.command == "seed-demo":
            created = seed_demo_events(db)
            print(f"Seeded {len(created)} demo events")


if __name__ == "__main__":
    main()

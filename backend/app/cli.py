from __future__ import annotations

import argparse
import os

from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ROOT_ENV_PATH
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User


def bootstrap_admin(db: Session) -> User:
    """Create or update the admin user configured via environment variables."""
    if ROOT_ENV_PATH.exists():
        load_dotenv(ROOT_ENV_PATH, override=False)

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


def main() -> None:
    """CLI entrypoint for backend administrative tasks."""
    parser = argparse.ArgumentParser(description="Event Ticket Booking backend CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("seed-admin", help="Bootstrap admin user from environment variables")

    args = parser.parse_args()
    if args.command == "seed-admin":
        with SessionLocal() as db:
            admin = bootstrap_admin(db)
            print(f"Bootstrapped admin user: {admin.email} (id={admin.id})")


if __name__ == "__main__":
    main()

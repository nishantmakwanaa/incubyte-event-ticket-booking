from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password, verify_password
from app.dependencies.auth import require_admin
from app.models.user import User


def test_password_hashing_uses_argon2_and_verifies() -> None:
    hashed = hash_password("StrongPass!123")

    assert hashed != "StrongPass!123"
    assert hashed.startswith("$argon2")
    assert verify_password("StrongPass!123", hashed) is True
    assert verify_password("WrongPass!123", hashed) is False


def test_register_user_creates_user_with_default_user_role(
    client: TestClient, db_session: Session
) -> None:
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Smith",
            "email": "Alice.Smith@Example.com",
            "password": "Password123!",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str) and len(data["access_token"]) > 10
    assert data["user"]["email"] == "alice.smith@example.com"
    assert data["user"]["name"] == "Alice Smith"
    assert data["user"]["role"] == "user"
    assert "password" not in data["user"]
    assert "password_hash" not in data["user"]

    stored = db_session.scalar(select(User).where(User.email == "alice.smith@example.com"))
    assert stored is not None
    assert stored.password_hash != "Password123!"
    assert stored.role == "user"


def test_register_ignores_client_supplied_admin_role(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Sneaky User",
            "email": "sneaky@example.com",
            "password": "Password123!",
            "role": "admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["user"]["role"] == "user"


def test_register_duplicate_email_returns_409(client: TestClient) -> None:
    payload = {
        "name": "Alice",
        "email": "alice@example.com",
        "password": "Password123!",
    }
    first = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201

    duplicate = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Two",
            "email": "ALICE@example.com",
            "password": "Password123!",
        },
    )
    assert duplicate.status_code == 409


def test_register_rejects_short_password_and_invalid_email(client: TestClient) -> None:
    bad_email = client.post(
        "/api/auth/register",
        json={"name": "Alice", "email": "not-an-email", "password": "Password123!"},
    )
    assert bad_email.status_code == 422

    short_pw = client.post(
        "/api/auth/register",
        json={"name": "Alice", "email": "alice@example.com", "password": "short"},
    )
    assert short_pw.status_code == 422


def test_login_returns_jwt_and_rejects_invalid_credentials(client: TestClient) -> None:
    client.post(
        "/api/auth/register",
        json={"name": "Bob", "email": "bob@example.com", "password": "Password123!"},
    )

    ok = client.post(
        "/api/auth/login",
        json={"email": "BOB@example.com", "password": "Password123!"},
    )
    assert ok.status_code == 200
    assert ok.json()["token_type"] == "bearer"
    assert ok.json()["user"]["email"] == "bob@example.com"

    wrong_pw = client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "WrongPassword!"},
    )
    assert wrong_pw.status_code == 401

    unknown_email = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "Password123!"},
    )
    assert unknown_email.status_code == 401


def test_auth_me_requires_valid_non_expired_token(client: TestClient) -> None:
    reg = client.post(
        "/api/auth/register",
        json={"name": "Carol", "email": "carol@example.com", "password": "Password123!"},
    )
    token = reg.json()["access_token"]
    user_id = reg.json()["user"]["id"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "carol@example.com"

    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    tampered = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.value"})
    assert tampered.status_code == 401

    settings = get_settings()
    expired_payload = {
        "sub": user_id,
        "role": "user",
        "exp": datetime.now(UTC) - timedelta(minutes=5),
    }
    expired_token = jwt.encode(
        expired_payload,
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )
    expired = client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert expired.status_code == 401


def test_require_admin_rejects_normal_user_and_allows_admin(
    client: TestClient, db_session: Session
) -> None:
    # Attach a temporary admin-guarded probe route on the test FastAPI app
    app: FastAPI = client.app  # type: ignore[assignment]

    @app.get("/api/_test/admin-only")
    def admin_probe(admin: Annotated[User, Depends(require_admin)]) -> dict[str, str]:
        return {"role": admin.role}

    reg = client.post(
        "/api/auth/register",
        json={"name": "Regular", "email": "regular@example.com", "password": "Password123!"},
    )
    user_token = reg.json()["access_token"]

    forbidden = client.get(
        "/api/_test/admin-only", headers={"Authorization": f"Bearer {user_token}"}
    )
    assert forbidden.status_code == 403

    admin = User(
        name="Admin User",
        email="admin@example.com",
        password_hash=hash_password("AdminPass123!"),
        role="admin",
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    admin_token = create_access_token(subject=str(admin.id), role=admin.role)
    allowed = client.get(
        "/api/_test/admin-only", headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert allowed.status_code == 200
    assert allowed.json()["role"] == "admin"

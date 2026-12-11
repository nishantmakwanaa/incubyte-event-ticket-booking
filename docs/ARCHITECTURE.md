# Architecture — Incubyte Event Ticket Booking System

## 1. System Overview

The Event Ticket Booking System is a full-stack web application consisting of a React + TypeScript Single-Page Application (SPA), a FastAPI REST API backend, and a PostgreSQL database.

```mermaid
flowchart LR
    Browser["React + TypeScript SPA<br/>(Vite / Tailwind CSS)"] -->|HTTPS/HTTP JSON + JWT Bearer| API["FastAPI Backend<br/>(Pydantic v2 + SQLAlchemy 2.x)"]
    API -->|SQL / Row Locks + Transactions| DB[("PostgreSQL 16<br/>Persistent Database")]
    Alembic["Alembic Migrations"] -->|Schema Versioning| DB
```

### Design Principles
- **Server as Source of Truth:** All authorization, seat availability, timing checks, and price calculations are enforced on the backend; the frontend mirrors constraints for usability only.
- **Explicit Domain Boundaries:** Routers handle HTTP transport and validation; service modules encapsulate domain rules and transactions; SQLAlchemy models enforce database-level invariants (`UNIQUE`, `CHECK`, `FOREIGN KEY`).
- **ACID Concurrency Safety:** Seat-mutating operations (`book`, `cancel`, `add-seats`) run inside explicit database transactions with row-level locks (`SELECT ... FOR UPDATE`).

---

## 2. Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| Backend API | Python 3.12+, FastAPI, Pydantic v2 | Strong typing, automatic OpenAPI docs, clean dependency injection |
| ORM & Migrations | SQLAlchemy 2.x, Alembic, `psycopg` v3 | Mature transactional control, explicit row locking, reproducible schema history |
| Database | PostgreSQL 16 | ACID transactions, `SELECT ... FOR UPDATE` row locks, native `NUMERIC` and `TIMESTAMPTZ` |
| Auth | Argon2id (`pwdlib[argon2]`) + JWT (`PyJWT`) | Memory-hard password hashing, stateless bearer auth with role claims |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, React Router | Fast builds, strict type safety, accessible responsive UI |
| Testing | `pytest`, `httpx`, Vitest, React Testing Library, Playwright | Unit, API integration, PostgreSQL concurrency, component, and E2E coverage |
| Infrastructure | Docker Compose, GitHub Actions | Consistent local PostgreSQL/app runtime and automated CI verification |

---

## 3. Data Model

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : places
    EVENTS ||--o{ BOOKINGS : receives

    USERS {
        uuid id PK
        string name
        string email UK
        string password_hash
        string role "user | admin"
        timestamptz created_at
    }

    EVENTS {
        uuid id PK
        string code UK
        string name
        string venue
        string category
        timestamptz starts_at
        numeric price "NUMERIC(10,2) >= 0"
        int available_seats "INT >= 0"
        timestamptz created_at
        timestamptz updated_at
    }

    BOOKINGS {
        uuid id PK
        uuid user_id FK
        uuid event_id FK
        int tickets "INT >= 1"
        numeric total_price "NUMERIC(10,2) >= 0"
        string status "confirmed | cancelled"
        timestamptz created_at
        timestamptz cancelled_at
    }
```

### Database Constraints & Policies
- **Unique Constraints:** `users.email` (normalized lowercase) and `events.code` (case-sensitive or normalized uppercase — normalized trimmed string, enforced by unique index).
- **Check Constraints:**
  - `users.role IN ('user', 'admin')`
  - `events.price >= 0`
  - `events.available_seats >= 0`
  - `bookings.tickets >= 1`
  - `bookings.total_price >= 0`
  - `bookings.status IN ('confirmed', 'cancelled')`
- **Money Representation:** All monetary amounts use `NUMERIC(10, 2)` in PostgreSQL and `decimal.Decimal` in Python—never binary floating-point (`float`). API responses serialize monetary values as two-decimal strings (e.g. `"49.99"`) to preserve exact precision.
- **Timezone Policy:** All timestamps are stored as UTC `TIMESTAMP WITH TIME ZONE`. API input timestamps must include a timezone offset or `Z` and are normalized to UTC; naive timestamps are rejected with `422`. API responses return UTC ISO-8601 strings; the frontend renders local browser time.

---

## 4. Request Flow

### Authentication & Authorization Flow
1. `POST /api/auth/register` validates name, email, and password complexity, hashes the password with Argon2id, assigns `role = "user"` unconditionally (ignoring any client-supplied role), and returns user metadata + JWT access token (or user payload).
2. `POST /api/auth/login` verifies credentials in constant time and issues a signed JWT containing `sub` (user ID), `role`, `iat`, and `exp`.
3. Protected routes resolve `get_current_user` from `Authorization: Bearer <token>`, querying the active user from the database so stale or deleted accounts fail closed (`401`).
4. Admin routes depend on `require_admin`, rejecting non-admin users with `403 Forbidden`.

### Booking Flow (`POST /api/events/{id}/book`)
1. Authenticate caller (`get_current_user`).
2. Validate request body (`tickets` must be a strict integer `>= 1`; booleans and floats are rejected).
3. Begin database transaction.
4. Acquire row lock on event: `SELECT ... FROM events WHERE id = :event_id FOR UPDATE`.
5. If event does not exist -> rollback, return `404`.
6. If `event.starts_at <= now_utc` -> rollback, return `400`/`409` ("Cannot book a past event").
7. If `event.available_seats < tickets` -> rollback, return `409 Conflict` ("Insufficient seats available").
8. Decrement `event.available_seats -= tickets`.
9. Snapshot `total_price = (event.price * tickets).quantize(Decimal("0.01"))`.
10. Insert `Booking(status="confirmed", ...)` and commit transaction.

### Cancellation Flow (`POST /api/bookings/{id}/cancel`)
1. Authenticate caller (`get_current_user`).
2. Begin database transaction.
3. Acquire row lock on booking (`SELECT ... FROM bookings WHERE id = :booking_id FOR UPDATE`).
4. Verify existence (`404`) and ownership (`booking.user_id == current_user.id`, else `403`).
5. Verify `booking.status == "confirmed"` (if already `"cancelled"`, rollback and return `409 Conflict`).
6. Acquire row lock on event (`SELECT ... FROM events WHERE id = booking.event_id FOR UPDATE`).
7. Verify `event.starts_at > now_utc` (if event already started, rollback and return `409 Conflict`).
8. Update `booking.status = "cancelled"`, `booking.cancelled_at = now_utc`, and `event.available_seats += booking.tickets`.
9. Commit transaction.

### Event Deletion Policy (`DELETE /api/events/{id}`)
- Admin event deletion hard-deletes the event and cascade-deletes any associated booking records (`ON DELETE CASCADE`), keeping admin lifecycle management straightforward without orphaned foreign keys.

---

## 5. Security Choices
- **Password Hashing:** Argon2id via `pwdlib[argon2]`. No plaintext passwords stored or logged.
- **JWT Handling:** Signed with HMAC-SHA256 using `SECRET_KEY` from environment variables (`>= 32` bytes recommended), strict `exp` claim validation, explicit algorithm pinning (`algorithms=["HS256"]`).
- **Admin Provisioning:** Public registration always forces `role="user"`. Initial admins are created via a dedicated CLI/bootstrap script (`python -m app.cli seed-admin`) reading `ADMIN_EMAIL` and `ADMIN_PASSWORD` from environment variables.
- **CORS & Input Validation:** Explicit allowlisted origins via `CORS_ORIGINS` env var; strict Pydantic v2 models (`extra="forbid"` on write schemas) and parameterized SQLAlchemy queries throughout.
- **Error Handling:** Consistent JSON error shape (`{"detail": "..."}`) without leaking stack traces or SQL internals in responses.

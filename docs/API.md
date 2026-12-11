# API Reference — Incubyte Event Ticket Booking System

Base URL (local development): `http://localhost:8000` (proxied via `/api` on `http://localhost:5173`).

All protected endpoints expect `Authorization: Bearer <access_token>`.  
All timestamps are UTC ISO-8601. All monetary amounts are serialized as 2-decimal strings (e.g. `"49.99"`).

---

## Health

### `GET /api/health`
Verifies API liveness and PostgreSQL connectivity.
- **200 OK:** `{"status": "ok", "database": "ok"}`
- **503 Service Unavailable:** `{"detail": "Database connection failed"}`

---

## Authentication

### `POST /api/auth/register`
Creates a standard `user` account (client-supplied `role` values are ignored).
- **Request Body:**
  ```json
  {
    "name": "Alice Smith",
    "email": "alice@example.com",
    "password": "StrongPassword123!"
  }
  ```
- **201 Created:**
  ```json
  {
    "access_token": "<jwt>",
    "token_type": "bearer",
    "user": {
      "id": "uuid",
      "name": "Alice Smith",
      "email": "alice@example.com",
      "role": "user",
      "created_at": "2026-12-11T07:45:00Z"
    }
  }
  ```
- **Errors:** `409` duplicate email, `422` validation failure (invalid email, blank name, password `< 8` chars).

### `POST /api/auth/login`
Authenticates an existing user or admin.
- **Request Body:** `{"email": "alice@example.com", "password": "StrongPassword123!"}`
- **200 OK:** Same `AuthResponse` payload as register.
- **Errors:** `401` invalid email or password.

### `GET /api/auth/me` *(Authenticated)*
Returns the current authenticated user's profile (`UserResponse`).
- **Errors:** `401` missing, expired, or invalid token.

---

## Events

### `GET /api/events`
Lists upcoming events (`starts_at > now_utc`) ordered chronologically.
- **200 OK:** Array of `EventResponse`.

### `GET /api/events/search`
Searches upcoming events (`starts_at > now_utc`) using optional query parameters:
- `name` — case-insensitive substring match on event name
- `venue` — case-insensitive substring match on venue
- `category` — case-insensitive substring match on category
- `start_date` / `end_date` — `YYYY-MM-DD` or ISO-8601 timestamp bounds
- `min_price` / `max_price` — non-negative decimal price bounds
- `q` — case-insensitive substring across name, venue, category, or code
- **Errors:** `422` if `start_date > end_date`, `min_price > max_price`, or malformed dates/prices.

### `GET /api/events/{event_id}`
Returns a single event by UUID (`404` if not found).

### `GET /api/events/manage` *(Admin only)*
Lists all events including past events for administrative management (`401`, `403`).

### `POST /api/events` *(Admin only)*
Creates an event.
- **Request Body:**
  ```json
  {
    "code": "CONF-2027-01",
    "name": "Software Craftsmanship Summit",
    "venue": "Bengaluru International Convention Centre",
    "category": "Conference",
    "starts_at": "2027-01-15T09:00:00Z",
    "price": "149.00",
    "available_seats": 120
  }
  ```
- **201 Created:** `EventResponse`.
- **Errors:** `401`, `403`, `409` duplicate `code`, `422` invalid fields (negative price/seats, naive datetime without timezone).

### `PUT /api/events/{event_id}` *(Admin only)*
Updates all event fields (`401`, `403`, `404`, `409` duplicate `code`, `422`).

### `DELETE /api/events/{event_id}` *(Admin only)*
Deletes an event and cascade-deletes associated bookings (`204 No Content`, `401`, `403`, `404`).

### `POST /api/events/{event_id}/add-seats` *(Admin only)*
Atomically increments `available_seats` under a row lock.
- **Request Body:** `{"seats": 25}` (strict integer `>= 1`).
- **200 OK:** Updated `EventResponse`.

---

## Bookings

### `POST /api/events/{event_id}/book` *(Authenticated)*
Atomically books seats under a `SELECT ... FOR UPDATE` PostgreSQL row lock, preserving `total_price = price * tickets`.
- **Request Body:** `{"tickets": 2}` (strict integer `>= 1`).
- **201 Created:** `BookingResponse` including embedded `event` summary.
- **Errors:** `401`, `404`, `409` event already started or insufficient seats, `422` invalid ticket count.

### `GET /api/bookings/me` *(Authenticated)*
Returns the authenticated user's bookings ordered newest-first.

### `POST /api/bookings/{booking_id}/cancel` *(Authenticated owner only)*
Cancels a `confirmed` booking before event start and restores `available_seats` once under row locks.
- **200 OK:** Updated `BookingResponse` (`status: "cancelled"`).
- **Errors:** `401`, `403` non-owner, `404`, `409` already cancelled or event already started.

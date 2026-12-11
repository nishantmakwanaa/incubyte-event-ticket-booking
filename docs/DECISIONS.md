# Architectural & Product Decisions

## ADR-001: PostgreSQL 16 with Pessimistic Row Locking (`SELECT ... FOR UPDATE`)
- **Context:** Concurrent ticket purchases for the final seats must never oversell, and concurrent duplicate cancellations must never double-restore seats.
- **Decision:** Run all tests and runtime against PostgreSQL 16 and guard seat-mutating transitions (`book_event`, `cancel_booking`, `add_event_seats`) with explicit `SELECT ... FOR UPDATE` row locks inside ACID transactions.
- **Consequence:** Competing transactions serialize cleanly at the row level while keeping unrelated events uncontended.

## ADR-002: Money & Timezone Representation
- **Context:** Floating-point arithmetic introduces rounding errors on financial snapshots, and naive timestamps cause booking-cutoff bugs across timezones.
- **Decision:** Store prices and booking `total_price` snapshots as `NUMERIC(10, 2)` with `decimal.Decimal` in Python (serialized as 2-decimal strings in JSON). Store all timestamps as UTC `TIMESTAMP WITH TIME ZONE` and reject naive `starts_at` payloads at the API boundary.

## ADR-003: Event Deletion Cascades Associated Bookings
- **Context:** Admins may delete obsolete or cancelled test events via `DELETE /api/events/{id}`.
- **Decision:** Deleting an event hard-deletes the event and cascade-deletes its associated booking rows (`ON DELETE CASCADE`), keeping event lifecycle management straightforward without orphaned records.

## ADR-004: Strict Whole-Number Validation & Role Enforcement
- **Context:** Pydantic's default `int` coercion accepts `True` (as `1`) or `2.0` floats unless restricted, and registration payloads might inject `role: "admin"`.
- **Decision:** Use `StrictInt` on `tickets`, `available_seats`, and `seats`, and ignore client-supplied `role` during registration while forcing `role="user"`. Admin provisioning is restricted to `python -m app.cli seed-admin` via environment variables.

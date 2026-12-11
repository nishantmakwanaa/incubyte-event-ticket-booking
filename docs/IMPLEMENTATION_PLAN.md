# Implementation Plan — Incubyte Event Ticket Booking System

## Workflow & Engineering Discipline
Every backend feature follows **Red-Green-Refactor TDD**:
1. **Red:** Write failing unit/integration tests describing the requirement and observe the failure (`pytest` output).
2. **Green:** Write the minimal production code to make the tests pass.
3. **Refactor:** Clean up duplication, improve naming/typing, and re-run tests to confirm green.
4. **Commit:** Commit test-first additions and implementation steps chronologically with descriptive messages and the AI `Co-authored-by` trailer.

---

## Phased Delivery Plan

### Phase 0 — Discovery, Alignment & Architecture (Current)
- Read all assessment documentation and align local `main` branch with `origin/main`.
- Author `docs/ARCHITECTURE.md` and `docs/IMPLEMENTATION_PLAN.md`.
- Confirm co-author trailer identity, event deletion policy, and Docker/PostgreSQL setup.

### Phase 1 — Backend Foundation & Authentication TDD
- Initialize `backend/` (`pyproject.toml`, FastAPI app factory, Pydantic settings, SQLAlchemy 2.x engine/session, Alembic config, `/api/health`).
- Initialize `docker-compose.yml`, `.env.example`, `.gitignore`.
- **TDD Cycle 1 (Config & Health):** Failing health test -> FastAPI health route + DB ping -> pass.
- **TDD Cycle 2 (Auth & Security):** Failing tests for user registration, duplicate email rejection (`409`), forced `user` role (ignoring `role: "admin"`), Argon2id password hashing, login (`200` with JWT, `401` on bad credentials), token validation, and `require_admin` (`403` for normal users).
- Initial Alembic migration for `users` table + admin bootstrap CLI (`app.cli`).

### Phase 2 — Events & Search Domain TDD
- Alembic migration for `events` table with unique `code` and `CHECK` constraints.
- **TDD Cycle 3 (Admin Event CRUD + Add Seats):** Failing tests for admin-only `POST /api/events`, duplicate `code` (`409`), boundary validation (negative price/seats, naive/invalid dates), `PUT /api/events/{id}` (including duplicate code on update), `DELETE /api/events/{id}` (with booking-history protection), and `POST /api/events/{id}/add-seats` (`tickets >= 1`, integer validation).
- **TDD Cycle 4 (Upcoming Listing & Search):** Failing tests for `GET /api/events` (upcoming events only, excluding past events, sorted by `starts_at`) and `GET /api/events/search` (filtering by `name`, `venue`, `category`, `start_date`/`end_date`, `min_price`/`max_price`, combined filters, invalid range validation).

### Phase 3 — Booking Domain & PostgreSQL Concurrency TDD
- Alembic migration for `bookings` table with `CHECK` constraints and FKs.
- **TDD Cycle 5 (Booking Rules):** Failing tests for valid booking, `tickets` validation (`0`, `-1`, floats, strings, exceeding `available_seats`), past event rejection, non-mutation of seats on failure, `total_price` snapshot preservation after later event price change.
- **TDD Cycle 6 (My Bookings & Cancellation):** Failing tests for `GET /api/bookings/me` isolation (user sees only own bookings), `POST /api/bookings/{id}/cancel` ownership (`403` for non-owner), pre-start timing check, single-cancellation guard (`409` on second cancel), and exact seat restoration.
- **TDD Cycle 7 (PostgreSQL Concurrency):** Dedicated multi-threaded / concurrent PostgreSQL integration tests verifying that competing booking requests for the final remaining seats never oversell (`available_seats` never drops below `0`, total confirmed tickets <= initial seats) and concurrent duplicate cancellations restore seats only once.

### Phase 4 — Frontend TDD, Integration & E2E
- Initialize `frontend/` (Vite + React + TypeScript + Tailwind CSS + React Router + Vitest + RTL).
- **Component TDD:** Write tests first for auth forms (validation, error display), event cards & search/filter bar (disabled states for sold-out/past events), booking modal/selector, My Bookings conditional cancel button, and admin event management forms (loading, empty, error states).
- Integrate strictly with the real FastAPI backend.
- Add seed data script for realistic upcoming events + demo accounts.
- Add Playwright E2E suite covering register/login, search/filter, booking, My Bookings, cancellation, and admin CRUD + add seats.

### Phase 5 — Quality, Security, CI & Documentation
- Run backend (`ruff`, `mypy`/`pyright`, `pytest --cov`), frontend (`eslint`, `tsc --noEmit`, `vitest`, `vite build`), and Playwright E2E checks.
- Add `.github/workflows/ci.yml` running backend + PostgreSQL tests and frontend checks.
- Security audit: CORS, JWT validation/expiry, Argon2id, role checks, parameterized queries, `.env.example` hygiene.
- Write `docs/API.md`, `docs/TESTING.md`, `docs/DEPLOYMENT.md`, `docs/DECISIONS.md`.

### Phase 6 — Evidence, Verification & Final Push
- Start the complete stack cleanly and capture real screenshots into `screenshots/`.
- Capture real test reports (with coverage) into `test-reports/`.
- Record demo video into `demo/` (or provide verified recording script if tooling is absent).
- Copy complete, unedited native AI session transcript into `prompts/` and update `prompts/README.md`.
- Complete `README.md` (including `My AI Usage`) and verify `docs/SUBMISSION_CHECKLIST.md`.
- Clean-clone / clean-DB verification, commit, push to `origin/main`, and verify GitHub state.

---

## Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| SQLite vs PostgreSQL locking differences | False confidence in concurrency safety | Run primary integration & concurrency tests directly against PostgreSQL 16 via Docker |
| Timezone bugs on boundary start times | Incorrectly allowing past bookings/cancellations | Enforce timezone-aware UTC `TIMESTAMPTZ` everywhere and reject naive timestamps at API boundary |
| Floating-point rounding errors in totals | Financial mismatch on snapshots | Use `NUMERIC(10, 2)` + Python `Decimal` exclusively |
| Docker Desktop stopped or unavailable locally | Blocks local Postgres container startup | Start Docker Desktop early; fail fast if Postgres is unreachable for concurrency tests |
| Missing prior AI chat export in `prompts/` | Assessment transparency requirement gap | Export this full Antigravity session into `prompts/` and flag any prior ChatGPT session needed from user |

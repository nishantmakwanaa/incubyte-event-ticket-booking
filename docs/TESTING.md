# Testing Strategy & Commands

## 1. Test Layers

1. **Backend Integration & Concurrency Tests (`backend/tests/`):**
   - Executed directly against **PostgreSQL 16** (`event_ticket_booking_test`), never SQLite mocks.
   - Covers health check, Argon2id hashing, JWT authentication & expiry, role guards, admin CLI seeding, event CRUD & unique codes, search filters & range boundaries, booking invariants, price snapshot immutability, cancellation rules, cascade deletion, and multi-threaded PostgreSQL concurrency (`ThreadPoolExecutor` + `threading.Barrier`).
2. **Backend Static Analysis:**
   - `ruff check app tests` for linting & import hygiene.
   - `mypy app` (`strict = true` + `pydantic.mypy`) for static type safety.
3. **Frontend Component & Integration Tests (`frontend/tests/`):**
   - Vitest + React Testing Library covering authentication validation/errors, sold-out/past disabled states, search empty state, conditional booking cancellation, and admin seat additions.
4. **End-to-End Tests (`frontend/tests/e2e/`):**
   - Playwright Chromium test exercising the real Vite frontend + FastAPI backend + PostgreSQL 16 end-to-end: admin login, event creation, adding seats, user registration, event search, ticket booking, My Bookings verification, booking cancellation, seat restoration, and admin cleanup.

---

## 2. Running Tests Locally

Ensure PostgreSQL 16 is running:
```bash
docker compose up -d db
```

### Backend Tests, Coverage, Lint & Typecheck
```bash
cd backend
.venv/Scripts/pytest.exe --cov=app --cov-report=term-missing -v   # Linux/macOS: .venv/bin/pytest
.venv/Scripts/ruff.exe check app tests
.venv/Scripts/mypy.exe app
```

### Frontend Tests, Lint & Build
```bash
cd frontend
npm test
npm run lint
npm run build
```

### End-to-End Playwright Tests
```bash
# Ensure admin user exists in dev DB first:
cd backend
.venv/Scripts/python.exe -m app.cli seed-admin

cd ../frontend
npm run test:e2e
```

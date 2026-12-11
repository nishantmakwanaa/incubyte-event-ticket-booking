# Test Execution Report — Incubyte Event Ticket Booking System

**Timestamp:** `2026-12-11T13:27:00+05:30`  
**Environment:** Windows 11, Python 3.12.10, Node.js v24.18.1, PostgreSQL 16 (`postgres:16-alpine` via Docker), Chromium 160 (Playwright)

---

## Summary

| Suite | Command | Result | Coverage / Notes |
|---|---|---|---|
| Backend Tests + Coverage | `pytest --cov=app --cov-report=term-missing -v` | **24 / 24 passed** | **91%** total statements (`658` stmts, `58` missed), executed against PostgreSQL 16 |
| Backend Linter | `ruff check app tests` | **Passed** | 0 errors |
| Backend Typecheck | `mypy app` (`strict = true`) | **Passed** | 0 errors across 25 source files |
| Frontend Tests + Coverage | `npm run test:coverage` | **6 / 6 passed** (4 files) | **67.33%** statements / **70.73%** branches (V8) |
| Frontend Linter | `npm run lint` | **Passed** | 0 errors |
| Frontend Typecheck & Build | `npm run build` (`tsc -b && vite build`) | **Passed** | Built `dist/assets/index-BpqeOVgC.js` (215.59 kB) |
| End-to-End Browser Suite | `npm run test:e2e` | **1 / 1 passed** (8.5s) | Real Chromium browser vs FastAPI + Vite + PostgreSQL 16 |

---

## 1. Backend Test Suite (`pytest`)

Command:
```bash
cd backend
.venv/Scripts/pytest.exe --cov=app --cov-report=term-missing -v
```

### Executed Tests (24 Passed, 0 Failed)
- `tests/test_auth.py::test_password_hashing_uses_argon2_and_verifies` — PASSED
- `tests/test_auth.py::test_register_user_creates_user_with_default_user_role` — PASSED
- `tests/test_auth.py::test_register_ignores_client_supplied_admin_role` — PASSED
- `tests/test_auth.py::test_register_duplicate_email_returns_409` — PASSED
- `tests/test_auth.py::test_register_rejects_short_password_and_invalid_email` — PASSED
- `tests/test_auth.py::test_login_returns_jwt_and_rejects_invalid_credentials` — PASSED
- `tests/test_auth.py::test_auth_me_requires_valid_non_expired_token` — PASSED
- `tests/test_auth.py::test_require_admin_rejects_normal_user_and_allows_admin` — PASSED
- `tests/test_bookings.py::test_booking_requires_authentication` — PASSED
- `tests/test_bookings.py::test_book_tickets_validates_quantity_seats_and_past_events_without_mutating_seats` — PASSED
- `tests/test_bookings.py::test_successful_booking_snapshots_total_price_when_event_price_later_changes` — PASSED
- `tests/test_bookings.py::test_user_only_sees_own_bookings_and_cannot_cancel_others` — PASSED
- `tests/test_bookings.py::test_cancel_booking_restores_seats_once_and_blocks_past_or_double_cancel` — PASSED
- `tests/test_bookings.py::test_concurrent_bookings_on_postgresql_never_oversell` — PASSED
- `tests/test_bookings.py::test_concurrent_cancellations_on_postgresql_restore_seats_exactly_once` — PASSED
- `tests/test_bookings.py::test_deleting_event_cascades_associated_bookings` — PASSED
- `tests/test_cli.py::test_bootstrap_admin_creates_and_is_idempotent` — PASSED
- `tests/test_cli.py::test_seed_demo_events_is_idempotent_and_creates_future_events` — PASSED
- `tests/test_events.py::test_only_admin_can_create_update_delete_and_add_seats` — PASSED
- `tests/test_events.py::test_duplicate_event_code_rejected_on_create_and_update` — PASSED
- `tests/test_events.py::test_event_validation_rejects_invalid_prices_seats_and_dates` — PASSED
- `tests/test_events.py::test_list_upcoming_events_excludes_past_and_sorts_by_start_time` — PASSED
- `tests/test_events.py::test_search_events_supports_all_filters_and_validates_ranges` — PASSED
- `tests/test_health.py::test_health_endpoint_returns_ok_and_database_connected` — PASSED

### Backend Coverage Summary
```text
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
app\cli.py                           66     15    77%   33, 35, 134-146, 150
app\core\config.py                   19      0   100%
app\core\database.py                 16      4    75%   27-31
app\core\security.py                 21      0   100%
app\dependencies\auth.py             34      2    94%   32, 45
app\main.py                          15      0   100%
app\models\booking.py                20      0   100%
app\models\event.py                  22      0   100%
app\models\user.py                   15      0   100%
app\routers\auth.py                  34      3    91%   34-36
app\routers\bookings.py              26      0   100%
app\routers\events.py                37      1    97%   41
app\routers\health.py                13      2    85%   17-18
app\schemas\auth.py                  44      2    95%   22, 34
app\schemas\booking.py               35      0   100%
app\schemas\event.py                 63      1    98%   20
app\services\booking_service.py      66      7    89%   32, 37-38, 89-90, 102-103
app\services\event_service.py       108     21    81%   22-23, 30-40, 56-58, 76-77, 119-120, 165-167, 188-189
---------------------------------------------------------------
TOTAL                               658     58    91%
```

---

## 2. Frontend Test Suite (`vitest`)

Command:
```bash
cd frontend
npm run test:coverage
```

### Executed Tests (6 Passed, 0 Failed)
- `tests/MyBookingsPage.test.tsx` (1 test) — PASSED
- `tests/AdminPage.test.tsx` (1 test) — PASSED
- `tests/EventsPage.test.tsx` (2 tests) — PASSED
- `tests/AuthPages.test.tsx` (2 tests) — PASSED

### Frontend Coverage Summary
- **All files:** `67.33%` Statements, `70.73%` Branches, `45.56%` Functions, `67.33%` Lines
- **Pages:** `LoginPage.tsx` (`96.51%`), `EventsPage.tsx` (`86.39%`), `RegisterPage.tsx` (`86.23%`), `MyBookingsPage.tsx` (`80.00%`), `AdminPage.tsx` (`72.15%`)
- **Components:** `SearchFilterBar.tsx` (`100%`), `EventCard.tsx` (`93.75%`)

---

## 3. End-to-End Test (`Playwright`)

Command:
```bash
cd frontend
npm run test:e2e
```
- `tests/e2e/app.spec.ts` (`full user and admin booking lifecycle end-to-end`) — **1 / 1 passed (8.5s)**

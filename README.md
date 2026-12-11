# Incubyte Event Ticket Booking System (`EventCraft`)

A full-stack Event Ticket Booking System built for the **Incubyte Software Craftsperson Apprenticeship** assessment using Test-Driven Development (TDD), FastAPI, PostgreSQL 16, SQLAlchemy 2.x, Alembic, React, TypeScript, and Tailwind CSS.

## Official References
- [Assessment PDF](https://drive.google.com/file/d/1x8nSpj2sd33phGl0xCqrxhf4jz1_SXQr/view)
- [Job Description PDF](https://drive.google.com/file/d/1K4OURj6Zkt5MPm2tYGdkazFcOF_FaN49/view)
- [Pre-Placement Talk FAQ](https://drive.google.com/file/d/16K41vTQ96NzyTrzGdbOph4ecxp9UVBBF/view)

## Key Features
- **Authentication & Authorization:** User registration and login with Argon2id password hashing and JWT bearer tokens. Public registration always assigns `role="user"`; admin routes enforce `role="admin"` server-side.
- **Event Discovery & Search:** Upcoming-only event listing sorted chronologically, with combined filters for event name, venue, category, date range, and price range.
- **Transactional Concurrency-Safe Booking:** Seat decrements and price-snapshot persistence run inside PostgreSQL ACID transactions using `SELECT ... FOR UPDATE` row locks so concurrent requests cannot oversell.
- **My Bookings & Cancellation:** Users view only their own bookings with locked-in `total_price` snapshots and can cancel confirmed bookings before event start, restoring seats atomically once.
- **Admin Dashboard:** Admin-only UI and APIs to create, edit, delete events (cascade-deleting associated bookings), and add seat inventory.

## Documentation
- [Architecture & Data Model](docs/ARCHITECTURE.md)
- [Implementation Plan](docs/IMPLEMENTATION_PLAN.md)
- [API Reference](docs/API.md)
- [Testing Guide](docs/TESTING.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Architectural Decisions](docs/DECISIONS.md)
- [Submission Checklist](docs/SUBMISSION_CHECKLIST.md)

---

## Prerequisites
- **Python 3.12+**
- **Node.js 20+** and `npm`
- **Docker & Docker Compose** (for PostgreSQL 16 or full-stack containers)

---

## Quick Start (Local Development)

### 1. Configure Environment
```bash
cp .env.example .env
```
Review `.env` and set your local values (note `.env` is gitignored).

### 2. Start PostgreSQL 16
```bash
docker compose up -d db
```

### 3. Backend Setup, Migrations & Seeding
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux:       source .venv/bin/activate
pip install -e ".[dev]"

alembic upgrade head
python -m app.cli seed-admin
python -m app.cli seed-demo
uvicorn app.main:app --reload --port 8000
```
API docs will be available at `http://localhost:8000/docs`.

### 4. Frontend Setup
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

---

## Full-Stack Docker Compose

To build and start PostgreSQL, FastAPI, and Nginx-served React together:
```bash
docker compose up --build -d
docker compose exec backend python -m app.cli seed-admin
docker compose exec backend python -m app.cli seed-demo
```
Open `http://localhost:3000`.

---

## Running Tests & Quality Checks

### Backend (`pytest` against PostgreSQL 16, `ruff`, `mypy`)
```bash
cd backend
pytest --cov=app --cov-report=term-missing -v
ruff check app tests
mypy app
```

### Frontend (`vitest`, `eslint`, TypeScript build, Playwright E2E)
```bash
cd frontend
npm run test:coverage
npm run lint
npm run build
npm run test:e2e
```

---

## Evidence & Test Results

- **Test Report:** [test-reports/TEST_REPORT.md](test-reports/TEST_REPORT.md) — **24/24 backend tests passed** (91% statement coverage, including multi-threaded PostgreSQL concurrency tests), **6/6 frontend tests passed**, **1/1 Playwright E2E passed**, `ruff` + `mypy --strict` + `eslint` + `tsc -b` all green.
- **Demo Walkthrough Video:** [demo/demo-walkthrough.webm](demo/demo-walkthrough.webm) ([demo guide](demo/README.md))

### Application Screenshots

| Upcoming Events | Filtered Search |
|---|---|
| ![Upcoming Events](screenshots/01-home-upcoming-events.png) | ![Filtered Search](screenshots/02-search-filtered-events.png) |

| User Registration | Booking Confirmed |
|---|---|
| ![User Registration](screenshots/03-register-account.png) | ![Booking Confirmed](screenshots/04-booking-confirmed.png) |

| My Bookings & Cancellation | Admin Event Management |
|---|---|
| ![My Bookings](screenshots/05-my-bookings.png) | ![Admin Dashboard](screenshots/06-admin-dashboard.png) |

| Mobile Responsive (390x844) |
|---|
| ![Mobile Responsive](screenshots/07-mobile-responsive.png) |

---

## My AI Usage

### Tools Used
- **ChatGPT (OpenAI):** Used prior to implementation to organize the assessment reference summary, submission checklist, and starter build guide.
- **Antigravity (Google):** Used during the end-to-end engineering workflow inside this workspace to design the architecture, execute Red-Green-Refactor TDD cycles across backend and frontend, configure Alembic migrations, Docker Compose, GitHub Actions CI, Playwright E2E tests, screenshots/video capture, and documentation.

### How AI Helped
- Structured the phased TDD workflow, writing failing tests before implementing each module (`auth`, `events`, `bookings`, PostgreSQL concurrency, and React component tests).
- Diagnosed real integration issues caught during verification (e.g., controlled number input UX bug in `EventCard.tsx`, Vitest/Vite TypeScript config separation, Windows port 8000 WSL relay conflict handled via configurable E2E proxy port, and `ObjectDeletedError` when reading expired SQLAlchemy instances after cascade delete).

### What I Reviewed & Verified
- Confirmed key design decisions explicitly before implementation: exact `Co-authored-by` trailer identity, cascade-delete semantics for `DELETE /api/events/{id}`, and Docker PostgreSQL usage.
- Verified real execution of all database migrations, `pytest` + PostgreSQL concurrency tests, `ruff`, `mypy --strict`, Vitest, `tsc -b`, Playwright E2E, Docker Compose builds, and inspected the captured screenshots directly.

### Reflection on Impact
Using AI with strict Red-Green-Refactor guardrails accelerated scaffolding and boilerplate while keeping correctness anchored in real PostgreSQL integration tests and browser verification. Rather than trusting generated code blindly, running `mypy --strict`, `ruff`, multi-threaded PostgreSQL tests, and Playwright E2E caught subtle edge cases early and ensured every documented command and artifact came from real execution.

### Complete AI Transcripts
Unedited AI session histories are stored in [`prompts/`](prompts/README.md). Every AI-assisted commit includes its `Co-authored-by` trailer.

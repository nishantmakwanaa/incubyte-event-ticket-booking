# Antigravity Master Prompt — Incubyte Event Ticket Booking System

You are working in a NEW repository created specifically for the Incubyte Software Craftsperson Apprenticeship assessment. Read `docs/ASSIGNMENT_REFERENCE.md` and the original assessment PDF before coding. The reference document is a checklist; the official PDF is authoritative if any wording differs.

## Mission

Build a complete, professional, full-stack Event Ticket Booking System that satisfies every requirement in the official assessment. Deliver production-minded source code, tests, working UI, real screenshots, test reports, setup documentation, AI-usage disclosures, and complete AI conversation history exports.

Do not merely produce a plan or mockup. Implement, run, test, inspect, fix, and document the actual application.

## Non-negotiable assessment rules

1. Use Test-Driven Development. For each meaningful backend behavior: write a failing test first (Red), run it and capture the failure, implement the smallest correct change (Green), rerun tests, then refactor without changing behavior.
2. Make the real Red-Green-Refactor process visible in chronological Git commits. Never fabricate old commits, fake test output, or manufacture a misleading history.
3. This is a fresh assessment repository. Do not copy code from another candidate, repository, previous kata, or template solution. Dependencies and standard scaffolding are fine.
4. Incubyte explicitly encourages AI use, but requires transparency. Every AI-assisted commit must include a `Co-authored-by` trailer for the AI tool. Ask me to confirm the exact co-author identity string if uncertain; do not invent an email address and silently claim it is official.
5. Add a detailed `My AI Usage` section to README describing the actual tools used, exact kinds of help received, what I reviewed/changed, and an honest reflection. Do not claim tools or work that did not happen.
6. Save complete AI chat histories for every session used on this assessment in the root `prompts/` directory, exactly as exported by each tool. Do not summarize, edit, truncate, or convert native exports. If a tool has no export feature, save a complete transcript and identify the tool. Redact only credentials, personal information, and local file paths as allowed by the assessment.
7. Do not fabricate screenshots, test reports, videos, deployment URLs, API results, or commit history. Capture evidence from the real running application.
8. Do not submit the Google Form or send emails. Prepare the repository and give me the final verified links/details so I can review and submit.

## Chosen stack

Use this stack unless a hard compatibility issue requires a documented change:
- Backend: Python 3.12+, FastAPI, Pydantic, SQLAlchemy 2.x, Alembic migrations, PostgreSQL.
- Authentication: secure password hashing (Argon2 or equivalent) and JWT bearer tokens.
- Backend tests: pytest, FastAPI TestClient/httpx; include PostgreSQL integration tests for transaction/concurrency-sensitive behavior.
- Frontend: React + TypeScript + Vite, Tailwind CSS, React Router, and a small, maintainable API/data-fetching layer.
- Frontend tests: Vitest + React Testing Library.
- End-to-end tests: Playwright.
- Local environment: Docker Compose for PostgreSQL and app services where practical.
- CI: GitHub Actions running backend tests, frontend tests, lint/type checks, and build.
Keep the architecture understandable and avoid unnecessary frameworks or overengineering.

## Required product behavior

### Data model
Create at least:
- User: id, name, unique email, password hash, role (`user` or `admin`), created timestamp.
- Event: id, unique event code, name, venue, category, timezone-aware start date/time, ticket price, available seats, created/updated timestamps.
- Booking: id, user FK, event FK, ticket count, total-price snapshot, booking timestamp, status (`confirmed` or `cancelled`).

Use database constraints for unique email and unique event code. Store money as Decimal/Numeric, never binary floating point. Store timestamps timezone-aware and document the timezone policy.

### Authentication and authorization
Implement:
- `POST /api/auth/register`
- `POST /api/auth/login`
- secure token issuance and authenticated route protection.
- Default registrations must always receive the normal user role. Never allow clients to self-register as admin.
- Admin-only operations must check role on the server, not merely hide buttons in the UI.
- Provide a safe, documented development admin bootstrap/seed command using environment variables. Never commit real credentials or hard-coded production passwords.

### Events API
Implement:
- `POST /api/events` — admin only, create event.
- `GET /api/events` — list upcoming events.
- `GET /api/events/search` — filter by name, venue, category, date range, and price range. Support sensible combinations and validation.
- `PUT /api/events/{id}` — admin only, update event.
- `DELETE /api/events/{id}` — admin only, delete event with safe handling of existing booking history; document the chosen rule.
- `POST /api/events/{id}/add-seats` — admin only, add a positive whole-number seat count.

Event code uniqueness must be enforced at both API and database levels. Duplicate create/update requests must return a clear, consistent client error.

### Booking API and business rules
Implement:
- `POST /api/events/{id}/book` with body such as `{"tickets": 2}`.
- `GET /api/bookings/me`.
- `POST /api/bookings/{id}/cancel`.

Mandatory invariants:
- Ticket count is an integer >= 1.
- Reject requests exceeding available seats; rejection must not mutate seat count.
- Reject booking an event whose start time is in the past.
- A successful booking stores the user, event, quantity, total price at booking time, timestamp, and confirmed status.
- Total price is event price at booking time multiplied by quantity; it must remain unchanged if event price changes later.
- A user may only view their own bookings.
- Only the booking owner can cancel.
- Cancellation is allowed only before the event starts.
- Only a confirmed booking may be cancelled. A second cancellation must fail clearly.
- Cancellation changes status and restores exactly the booked number of seats exactly once.
- Booking creation and seat decrement must be atomic and concurrency-safe. Use appropriate database transactions/row locking or an equivalent strategy so two concurrent requests cannot oversell the last seats.
- Add tests for simultaneous/competing bookings against PostgreSQL where possible. Do not claim concurrency safety based only on SQLite tests.

### Frontend
Build a polished, responsive SPA with:
- Register and login pages with validation and clear error states.
- Upcoming events homepage/dashboard with event cards and useful details.
- Search/filter UI for name, venue, category, date range, and price range.
- Booking quantity selection and clear confirmation/error feedback.
- Disable booking when sold out or event has started; backend remains authoritative.
- My Bookings page with status, quantity, price snapshot, event details, and conditional Cancel action.
- Admin dashboard/forms to create, edit, delete events, and add seats.
- Loading, empty, unauthorized, validation, network-error, and success states.
- Accessible labels, keyboard navigation, responsive layouts, and consistent visual design.
Do not use fake hard-coded event data in the final app; seed the persistent database for local demo.

## Required implementation sequence

Work in phases. At the start of each phase, inspect the repository and current tests. Do not skip ahead.

### Phase 0 — Discovery and architecture
- Read official assessment and docs.
- Inspect repo, tool versions, and environment.
- Write `docs/ARCHITECTURE.md` with a small architecture diagram, data model, request flow, security choices, and transaction strategy.
- Write `docs/IMPLEMENTATION_PLAN.md` with phased tasks and risks.
- Confirm any ambiguous product decisions with me before implementing them.
- Initialize backend/frontend structure and Docker Compose only after the design is clear.

### Phase 1 — Backend foundation and TDD
- Establish backend project, config, database session, migrations, health endpoint, and test setup.
- Write tests first for registration, login, password hashing, token validation, and role protection.
- Demonstrate Red, implement, demonstrate Green, refactor.
- Commit each coherent step with descriptive messages and the required AI co-author trailer.

### Phase 2 — Events and search TDD
- Write failing tests for event creation, duplicate codes, update, delete, add seats, upcoming-only listing, and all search filters.
- Implement and refactor in small steps.
- Include boundary tests for invalid dates/prices/seats and duplicate codes.

### Phase 3 — Booking domain TDD
- Write failing tests first for valid booking, zero/negative/non-integer ticket counts, insufficient seats, past events, total-price snapshot, ownership, cancellation timing, repeated cancellation, seat restoration, and admin/user permissions.
- Add transaction/concurrency tests with PostgreSQL.
- Ensure invalid requests never mutate seats.
- Implement and refactor until the tests pass.

### Phase 4 — Frontend TDD and integration
- Build auth flows, event list/search, booking flow, bookings page, and admin pages.
- Write component tests before implementation for critical states and validation.
- Integrate with the real API; do not leave mock services in the production path.
- Add Playwright end-to-end tests for registration/login, browse/search, booking, booking history, cancellation, and admin event management.

### Phase 5 — Quality, security, CI, and docs
- Run formatting, lint, type checks, backend tests, frontend tests, E2E tests, and production builds.
- Add GitHub Actions.
- Check CORS, secrets handling, password hashing, JWT expiry/validation, authorization, input validation, SQL injection exposure, and error responses.
- Add `docs/API.md`, `docs/TESTING.md`, `docs/DEPLOYMENT.md`, and `docs/DECISIONS.md`.
- Ensure `.env.example` contains placeholders only; `.env` is ignored.
- Add seed data with realistic future events and a documented admin bootstrap command.

### Phase 6 — Evidence and submission package
- Start the complete app using documented commands.
- Use Playwright or a real browser to capture genuine screenshots into `screenshots/`: home/events, search results, login/register, booking flow, My Bookings, admin dashboard, and responsive/mobile view.
- Generate a real test report in `test-reports/` with command, timestamp, environment, pass/fail counts, and coverage if available. Do not write a green report unless tests actually passed.
- Record a short real demo video if the environment supports it. Save it in `demo/` or provide a verified hosted link. Video is supporting evidence; screenshots and test report are mandatory.
- Add the full AI conversation exports to `prompts/` exactly as required. Create `prompts/README.md` explaining which complete native exports are present and which tool produced each one; do not substitute this index for the exports.
- Complete README with project summary, features, architecture, prerequisites, exact local setup/run steps, migration/seed commands, test commands, screenshots, test report, deployment link only if verified, and the mandatory `My AI Usage` section.
- Verify a fresh clone can be set up using only README instructions.

## Git workflow requirements
- Use small, descriptive commits.
- For AI-assisted commits, append a blank line and the appropriate `Co-authored-by: ...` trailer. Confirm the exact identity string with me if needed.
- Commit test-first changes before implementation changes so the actual history demonstrates TDD.
- Do not squash away the Red-Green-Refactor evidence.
- Never add secrets, `.env`, tokens, passwords, private keys, or personal local paths.
- Push only to the assessment repository's configured origin after confirming the remote URL.

## Required repository layout

Adapt only if there is a strong reason and document it:

backend/
  app/
  tests/
  alembic/
frontend/
  src/
  tests/
docs/
  ASSIGNMENT_REFERENCE.md
  ARCHITECTURE.md
  IMPLEMENTATION_PLAN.md
  API.md
  TESTING.md
  DEPLOYMENT.md
  DECISIONS.md
prompts/
  README.md
  [complete, unedited exports from every AI session]
screenshots/
test-reports/
demo/
.github/workflows/
README.md
.env.example
.gitignore
docker-compose.yml

## Completion gate — do not claim done prematurely

Before declaring completion:
1. Show the exact commands run and their real outputs.
2. Show backend/frontend/E2E test results and coverage where available.
3. Verify database migrations from a clean database.
4. Verify all mandatory endpoints and role restrictions.
5. Verify booking/cancellation invariants and concurrent seat safety.
6. Verify all screenshots/video are real captures from the running app.
7. Verify AI chat history files are complete, unedited native exports.
8. Verify README setup from a fresh clone.
9. List every required deliverable and its exact repository path.
10. Report any incomplete item honestly with the reason and next action.

Start with Phase 0. Read the official assessment file and this repository's instructions. Then proceed methodically, keeping me informed when a decision or real-world action requires my input. Do not invent missing requirements. 

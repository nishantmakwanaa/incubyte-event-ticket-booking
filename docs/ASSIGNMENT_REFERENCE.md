# Incubyte Assessment Reference — Event Ticket Booking System

**Source:** Incubyte email titled “Assessment | Incubyte Software Craftsperson Apprenticeship”, received 10 December 2026.  
**Assessment file:** [Event Ticket Booking System Incubyte Assessment.pdf](https://drive.google.com/file/d/1x8nSpj2sd33phGl0xCqrxhf4jz1_SXQr/view)  
**Job description:** [Software Craftsperson Apprentice Job Description.pdf](https://drive.google.com/file/d/1K4OURj6Zkt5MPm2tYGdkazFcOF_FaN49/view)  
**FAQs:** [Incubyte pre-placement talk FAQ.pdf](https://drive.google.com/file/d/16K41vTQ96NzyTrzGdbOph4ecxp9UVBBF/view)  
**Submission form:** [Google Form](https://forms.gle/DJWQJkLJSkimkq5RA)

> This file is a practical checklist/summary of the official assessment, not a replacement for the original PDF. Keep the original PDF available while implementing.

## 1. Objective

Build a full-stack Event Ticket Booking System using a REST API, a persistent database, a React single-page application, automated tests, and a disciplined Test-Driven Development workflow.

## 2. Backend requirements

Permitted backend choices include Node.js/TypeScript with Express or NestJS, Python with Django or FastAPI, or Ruby on Rails. Use a persistent database; an in-memory database is not acceptable.

### Authentication
- `POST /api/auth/register`
- `POST /api/auth/login`
- Token-based authentication (for example JWT).
- Users must be able to register and log in.
- Certain endpoints must be protected.
- Admin-only operations must enforce an admin role on the server.

### Events
- `POST /api/events` — create an event (admin only).
- `GET /api/events` — list upcoming events.
- `GET /api/events/search` — search by name, venue, category, date range, or price range.
- `PUT /api/events/:id` — update event details (admin only).
- `DELETE /api/events/:id` — delete an event (admin only).
- `POST /api/events/:id/add-seats` — add seats (admin only).

Each event needs a unique ID, unique event code, name, venue, category, date/time, ticket price, and available seat count.

### Bookings
- `POST /api/events/:id/book` — authenticated user books a requested ticket count; request example: `{"tickets": 2}`.
- `GET /api/bookings/me` — show the current user's bookings.
- `POST /api/bookings/:id/cancel` — cancel a booking, subject to ownership and timing rules.

## 3. Mandatory business rules

- Event codes must be unique. Duplicate codes on create/update must be rejected clearly.
- Ticket count must be a whole number of at least 1 and cannot exceed available seats.
- Invalid booking requests must not change the seat count.
- Past events cannot be booked.
- Every successful booking must store the user, event, ticket count, total price, booking timestamp, and status (`confirmed` or `cancelled`).
- Total price is the ticket price at booking time multiplied by ticket count; preserve this amount even if the event price later changes.
- Only the booking owner can cancel.
- Cancellation is allowed only before the event starts.
- Cancellation marks the booking cancelled and restores its seats.
- A booking cannot be cancelled twice.
- Implement booking/seat updates transactionally to prevent overselling under concurrent requests.

## 4. Frontend requirements

Use HTML5, CSS3, Tailwind CSS, and React.

- Registration and login forms.
- Responsive homepage/dashboard showing upcoming events.
- Event search and filters.
- A Book action with a ticket-count selector.
- Disable booking for sold-out events and events that have already started.
- My Bookings page for the authenticated user.
- Show Cancel only when cancellation is valid.
- Admin UI to create, update, delete events, and add seats.
- Visually polished, responsive, accessible UX with loading, empty, and error states.

## 5. Engineering process and quality

- Use Test-Driven Development: write tests first, observe failure (Red), implement the smallest change (Green), then refactor.
- Make the Red-Green-Refactor progression visible in real commit history, especially for backend logic.
- Write meaningful tests and aim for high coverage.
- Follow clean-code and SOLID principles; use clear names and maintainable modules.
- Commit frequently with descriptive messages.
- Use a new repository created after receiving this assessment. Do not reuse an earlier kata repository.
- Do not copy code from other repositories or developers.

## 6. AI usage policy — mandatory

Incubyte encourages and expects AI-tool usage, but requires transparency.

- For every commit where an AI tool was used, add the AI as a co-author in the commit message.
- Add a `My AI Usage` section to `README.md`, naming the tools, explaining how each was used, and reflecting honestly on its impact.
- Be ready to discuss AI usage during the interview.
- Put the complete AI chat history for every session used on this assessment in the root `prompts/` folder, exactly as exported/saved by the tool (`.md`, `.json`, `.jsonl`, `.txt`, or public share links).
- Do not summarize, edit, or convert exported histories. If a tool cannot export history, save a complete copy of each conversation and name the tool.
- Credentials, personal information, and local file paths may be redacted.

## 7. Deliverables

- Public GitHub repository link, or a Git bundle if choosing the private-repository route.
- Comprehensive `README.md` with project explanation, backend/frontend setup and run instructions, screenshots, and mandatory `My AI Usage` section.
- Screenshots showing the final application in action.
- Test report showing test-suite results.
- Complete AI chat histories in `prompts/`.
- Optional bonus: deployed live application (e.g. Vercel, Netlify, Heroku, AWS). The FAQ says live deployment and CI/CD can strengthen the submission.

**Submission deadline from the email:** 13 December 2026, 10:00 PM IST.  
**Google Form:** https://forms.gle/DJWQJkLJSkimkq5RA

## 8. Evidence accuracy

Screenshots and videos must come from the actual running application. Do not fabricate UI evidence, test results, deployment URLs, or AI chat history. A demo video is useful supporting evidence but is not listed as a mandatory deliverable in the assessment PDF; screenshots and a test report are mandatory.

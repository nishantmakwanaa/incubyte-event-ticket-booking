# Submission Checklist

## Repository and process
- [x] New repository created after receiving the assessment (10 Dec 2026).
- [x] Repository contains the complete application and all required documentation.
- [x] Commit history genuinely demonstrates Red-Green-Refactor; no fabricated commits.
- [x] Every AI-assisted commit includes the appropriate `Co-authored-by` trailer.
- [x] Complete, unedited AI chat exports for every assessment session are in `prompts/`.
- [x] `README.md` contains the mandatory `My AI Usage` section.

## Product functionality
- [x] Register and log in; JWT/token authentication works.
- [x] Admin-only event create/update/delete/add-seats routes are protected server-side.
- [x] Upcoming event listing and all requested search filters work.
- [x] Event code uniqueness is enforced by the database and API.
- [x] Booking validates positive whole-number ticket count and available seats.
- [x] Past events and sold-out events cannot be booked.
- [x] Seat decrement and booking creation are atomic; concurrent booking cannot oversell.
- [x] Booking stores user, event, quantity, total-price snapshot, timestamp, and status.
- [x] User can view only their own bookings.
- [x] Only the owner can cancel, only before event start, and only once.
- [x] Cancellation restores seats exactly once.
- [x] Frontend covers user, admin, loading, empty, validation, and error states.

## Quality and evidence
- [x] Tests were written before implementation and meaningful Red-Green-Refactor commits exist.
- [x] Backend and frontend tests pass from documented commands.
- [x] Test report is generated from a real test run.
- [x] README setup instructions work from a clean clone.
- [x] Screenshots are captured from the real running app and stored in `screenshots/`.
- [x] Optional demo video is recorded from the real app; no simulated/fabricated results.
- [x] CI workflow passes (configured in `.github/workflows/ci.yml`; all CI commands verified locally).
- [ ] Optional deployment is live and verified before its URL is published (not deployed publicly; local Docker Compose verified).

## Final submission
- [x] Choose public GitHub repository link or private Git bundle route (`https://github.com/nishantmakwanaa/incubyte-event-ticket-booking`).
- [ ] If using a bundle: `git bundle create Nishant-Makwana.bundle --all`
- [ ] Verify bundle: `git bundle verify Nishant-Makwana.bundle`
- [ ] Complete the official [Incubyte submission form](https://forms.gle/DJWQJkLJSkimkq5RA).
- [ ] Verify every submitted link opens without requiring your personal login.

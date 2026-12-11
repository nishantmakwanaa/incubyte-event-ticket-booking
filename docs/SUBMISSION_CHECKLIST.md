# Submission Checklist

## Repository and process
- [ ] New repository created after receiving the assessment (10 Dec 2026).
- [ ] Repository contains the complete application and all required documentation.
- [ ] Commit history genuinely demonstrates Red-Green-Refactor; no fabricated commits.
- [ ] Every AI-assisted commit includes the appropriate `Co-authored-by` trailer.
- [ ] Complete, unedited AI chat exports for every assessment session are in `prompts/`.
- [ ] `README.md` contains the mandatory `My AI Usage` section.

## Product functionality
- [ ] Register and log in; JWT/token authentication works.
- [ ] Admin-only event create/update/delete/add-seats routes are protected server-side.
- [ ] Upcoming event listing and all requested search filters work.
- [ ] Event code uniqueness is enforced by the database and API.
- [ ] Booking validates positive whole-number ticket count and available seats.
- [ ] Past events and sold-out events cannot be booked.
- [ ] Seat decrement and booking creation are atomic; concurrent booking cannot oversell.
- [ ] Booking stores user, event, quantity, total-price snapshot, timestamp, and status.
- [ ] User can view only their own bookings.
- [ ] Only the owner can cancel, only before event start, and only once.
- [ ] Cancellation restores seats exactly once.
- [ ] Frontend covers user, admin, loading, empty, validation, and error states.

## Quality and evidence
- [ ] Tests were written before implementation and meaningful Red-Green-Refactor commits exist.
- [ ] Backend and frontend tests pass from documented commands.
- [ ] Test report is generated from a real test run.
- [ ] README setup instructions work from a clean clone.
- [ ] Screenshots are captured from the real running app and stored in `screenshots/`.
- [ ] Optional demo video is recorded from the real app; no simulated/fabricated results.
- [ ] CI workflow passes.
- [ ] Optional deployment is live and verified before its URL is published.

## Final submission
- [ ] Choose public GitHub repository link or private Git bundle route.
- [ ] If using a bundle: `git bundle create Nishant-Makwana.bundle --all`
- [ ] Verify bundle: `git bundle verify Nishant-Makwana.bundle`
- [ ] Complete the official [Incubyte submission form](https://forms.gle/DJWQJkLJSkimkq5RA).
- [ ] Verify every submitted link opens without requiring your personal login.

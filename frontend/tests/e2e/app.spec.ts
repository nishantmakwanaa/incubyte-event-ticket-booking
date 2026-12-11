import { expect, test } from "@playwright/test";

const ADMIN_EMAIL = process.env.ADMIN_EMAIL ?? "admin@example.com";
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD ?? "LocalDevAdminPassword!123";

test("full user and admin booking lifecycle end-to-end", async ({ page }) => {
  const suffix = Date.now();
  const eventCode = `E2E-${suffix}`;
  const eventName = `Playwright Live Summit ${suffix}`;
  const userEmail = `e2e.user.${suffix}@example.com`;

  const futureDate = new Date(Date.now() + 86_400_000 * 10);
  const localDatetimeValue = new Date(
    futureDate.getTime() - futureDate.getTimezoneOffset() * 60_000
  )
    .toISOString()
    .slice(0, 16);

  // 1. Admin signs in and creates an event + adds seats
  await page.goto("/login");
  await page.getByLabel("Email Address").fill(ADMIN_EMAIL);
  await page.getByLabel("Password").fill(ADMIN_PASSWORD);
  await page.getByRole("button", { name: "Sign In" }).click();

  await expect(page).toHaveURL(/\/admin$/);
  await expect(page.getByRole("heading", { name: "Admin Event Management" })).toBeVisible();

  await page.getByLabel("Event Code").fill(eventCode);
  await page.getByLabel("Event Name").fill(eventName);
  await page.getByLabel("Venue").fill("Bengaluru E2E Arena");
  await page.getByLabel("Category").fill("Conference");
  await page.getByLabel("Date & Time").fill(localDatetimeValue);
  await page.getByLabel("Ticket Price ($)").fill("75.00");
  await page.getByLabel("Available Seats").fill("50");
  await page.getByRole("button", { name: "Create Event" }).click();

  await expect(page.getByText(`Created event "${eventName}".`)).toBeVisible();

  const seatsInput = page.getByLabel(`Add seats for ${eventName}`);
  await seatsInput.fill("15");
  const eventRow = page.locator("div", { hasText: eventName }).filter({ has: seatsInput }).first();
  await eventRow.getByRole("button", { name: "+ Add Seats" }).click();
  await expect(page.getByText(`Added 15 seats to "${eventName}".`)).toBeVisible();

  // Sign out admin
  await page.getByRole("button", { name: "Sign Out" }).click();

  // 2. Register a new standard user
  await page.goto("/register");
  await page.getByLabel("Full Name").fill("E2E Craftsperson");
  await page.getByLabel("Email Address").fill(userEmail);
  await page.getByLabel("Password").fill("StrongPass123!");
  await page.getByRole("button", { name: "Create Account" }).click();

  await expect(page).toHaveURL(/\/$/);
  await expect(page.getByText("E2E Craftsperson")).toBeVisible();

  // 3. Search for the newly created event and book 2 tickets
  await page.getByLabel("Event Name").fill(eventName);
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.getByRole("heading", { name: eventName })).toBeVisible();
  await expect(page.getByText("65 seats available")).toBeVisible();

  await page.getByLabel(`Tickets for ${eventName}`).fill("2");
  await page.getByRole("button", { name: "Book Tickets" }).click();
  await expect(page.getByText(/Booking confirmed/i)).toBeVisible();
  await expect(page.getByText("63 seats available")).toBeVisible();

  // 4. Verify My Bookings and cancel booking
  await page.getByRole("link", { name: "View My Bookings" }).click();
  await expect(page).toHaveURL(/\/bookings$/);
  await expect(page.getByRole("heading", { name: eventName })).toBeVisible();
  await expect(page.getByText("$150.00")).toBeVisible();

  await page.getByRole("button", { name: "Cancel Booking" }).click();
  await expect(page.getByText("Booking cancelled and seats restored.")).toBeVisible();

  // Verify seats restored on events page
  await page.getByRole("link", { name: "Upcoming Events" }).click();
  await page.getByLabel("Event Name").fill(eventName);
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.getByText("65 seats available")).toBeVisible();

  // 5. Admin cleans up E2E event
  await page.getByRole("button", { name: "Sign Out" }).click();
  await page.goto("/login");
  await page.getByLabel("Email Address").fill(ADMIN_EMAIL);
  await page.getByLabel("Password").fill(ADMIN_PASSWORD);
  await page.getByRole("button", { name: "Sign In" }).click();
  await expect(page).toHaveURL(/\/admin$/);

  const deleteRow = page
    .locator("div", { hasText: eventName })
    .filter({ has: page.getByLabel(`Add seats for ${eventName}`) })
    .first();
  await deleteRow.getByRole("button", { name: "Delete" }).click();
  await expect(page.getByText(`Deleted event "${eventName}".`)).toBeVisible();
});

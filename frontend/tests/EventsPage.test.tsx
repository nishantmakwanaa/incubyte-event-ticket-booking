import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { AuthProvider } from "../src/context/AuthContext";
import { EventsPage } from "../src/pages/EventsPage";
import { api } from "../src/api/client";

describe("EventsPage", () => {
  it("disables booking for sold-out and past events and allows booking available events", async () => {
    const user = userEvent.setup();
    const futureIso = new Date(Date.now() + 86_400_000).toISOString();
    const pastIso = new Date(Date.now() - 86_400_000).toISOString();

    localStorage.setItem("auth_token", "fake-jwt");
    vi.spyOn(api, "getMe").mockResolvedValue({
      id: "u1",
      name: "Alice",
      email: "alice@example.com",
      role: "user",
      created_at: futureIso,
    });
    vi.spyOn(api, "listEvents").mockResolvedValue([
      {
        id: "ev-open",
        code: "OPEN-1",
        name: "Open Summit",
        venue: "Hall A",
        category: "Tech",
        starts_at: futureIso,
        price: "50.00",
        available_seats: 5,
        created_at: futureIso,
        updated_at: futureIso,
      },
      {
        id: "ev-sold",
        code: "SOLD-1",
        name: "Sold Out Show",
        venue: "Hall B",
        category: "Music",
        starts_at: futureIso,
        price: "30.00",
        available_seats: 0,
        created_at: futureIso,
        updated_at: futureIso,
      },
      {
        id: "ev-past",
        code: "PAST-1",
        name: "Started Meetup",
        venue: "Hall C",
        category: "Tech",
        starts_at: pastIso,
        price: "20.00",
        available_seats: 10,
        created_at: pastIso,
        updated_at: pastIso,
      },
    ]);
    const bookSpy = vi.spyOn(api, "bookEvent").mockResolvedValue({
      id: "bk-1",
      user_id: "u1",
      event_id: "ev-open",
      tickets: 2,
      total_price: "100.00",
      status: "confirmed",
      created_at: futureIso,
      cancelled_at: null,
      event: {
        id: "ev-open",
        code: "OPEN-1",
        name: "Open Summit",
        venue: "Hall A",
        category: "Tech",
        starts_at: futureIso,
        price: "50.00",
      },
    });

    render(
      <MemoryRouter>
        <AuthProvider>
          <EventsPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText("Open Summit")).toBeInTheDocument();
    expect(screen.getByText("Sold Out Show")).toBeInTheDocument();
    expect(screen.getByText("Started Meetup")).toBeInTheDocument();

    const bookButtons = screen.getAllByRole("button", { name: /book|sold out|event started/i });
    expect(bookButtons[0]).toBeEnabled();
    expect(bookButtons[1]).toBeDisabled();
    expect(bookButtons[2]).toBeDisabled();

    const qtyInput = screen.getByLabelText(/tickets for open summit/i);
    await user.clear(qtyInput);
    await user.type(qtyInput, "2");
    await user.click(bookButtons[0]);

    await waitFor(() => {
      expect(bookSpy).toHaveBeenCalledWith("ev-open", 2);
    });
    expect(await screen.findByText(/booking confirmed/i)).toBeInTheDocument();
  });

  it("shows empty state when search returns no matches", async () => {
    const user = userEvent.setup();
    vi.spyOn(api, "listEvents").mockResolvedValue([]);
    vi.spyOn(api, "searchEvents").mockResolvedValue([]);

    render(
      <MemoryRouter>
        <AuthProvider>
          <EventsPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText(/no upcoming events match/i)).toBeInTheDocument();
    await user.type(screen.getByLabelText(/event name/i), "Nonexistent");
    await user.click(screen.getByRole("button", { name: /search/i }));
    expect(await screen.findByText(/no upcoming events match/i)).toBeInTheDocument();
  });
});

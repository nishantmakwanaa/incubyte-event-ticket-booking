import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { api } from "../src/api/client";
import { AuthProvider } from "../src/context/AuthContext";
import { MyBookingsPage } from "../src/pages/MyBookingsPage";

describe("MyBookingsPage", () => {
  it("shows cancel button only for confirmed future bookings and cancels on click", async () => {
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
    vi.spyOn(api, "getMyBookings").mockResolvedValue([
      {
        id: "bk-future",
        user_id: "u1",
        event_id: "ev-1",
        tickets: 2,
        total_price: "120.00",
        status: "confirmed",
        created_at: futureIso,
        cancelled_at: null,
        event: {
          id: "ev-1",
          code: "CONF-1",
          name: "Future Conf",
          venue: "Hall A",
          category: "Tech",
          starts_at: futureIso,
          price: "60.00",
        },
      },
      {
        id: "bk-cancelled",
        user_id: "u1",
        event_id: "ev-2",
        tickets: 1,
        total_price: "40.00",
        status: "cancelled",
        created_at: futureIso,
        cancelled_at: futureIso,
        event: {
          id: "ev-2",
          code: "CONF-2",
          name: "Cancelled Show",
          venue: "Hall B",
          category: "Music",
          starts_at: futureIso,
          price: "40.00",
        },
      },
      {
        id: "bk-past",
        user_id: "u1",
        event_id: "ev-3",
        tickets: 1,
        total_price: "30.00",
        status: "confirmed",
        created_at: pastIso,
        cancelled_at: null,
        event: {
          id: "ev-3",
          code: "CONF-3",
          name: "Past Meetup",
          venue: "Hall C",
          category: "Tech",
          starts_at: pastIso,
          price: "30.00",
        },
      },
    ]);

    const cancelSpy = vi.spyOn(api, "cancelBooking").mockResolvedValue({
      id: "bk-future",
      user_id: "u1",
      event_id: "ev-1",
      tickets: 2,
      total_price: "120.00",
      status: "cancelled",
      created_at: futureIso,
      cancelled_at: futureIso,
      event: {
        id: "ev-1",
        code: "CONF-1",
        name: "Future Conf",
        venue: "Hall A",
        category: "Tech",
        starts_at: futureIso,
        price: "60.00",
      },
    });

    render(
      <MemoryRouter>
        <AuthProvider>
          <MyBookingsPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText("Future Conf")).toBeInTheDocument();
    expect(screen.getByText("$120.00")).toBeInTheDocument();

    // Only one Cancel Booking button should exist (for bk-future)
    const cancelButtons = screen.getAllByRole("button", { name: /cancel booking/i });
    expect(cancelButtons).toHaveLength(1);

    await user.click(cancelButtons[0]);
    await waitFor(() => {
      expect(cancelSpy).toHaveBeenCalledWith("bk-future");
    });
    expect(await screen.findByText(/booking cancelled/i)).toBeInTheDocument();
  });
});

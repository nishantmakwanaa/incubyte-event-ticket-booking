import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { api } from "../src/api/client";
import { AuthProvider } from "../src/context/AuthContext";
import { AdminPage } from "../src/pages/AdminPage";

describe("AdminPage", () => {
  it("allows admin to create an event and add seats", async () => {
    const user = userEvent.setup();
    const futureIso = new Date(Date.now() + 86_400_000 * 5).toISOString();

    localStorage.setItem("auth_token", "admin-jwt");
    vi.spyOn(api, "getMe").mockResolvedValue({
      id: "admin-1",
      name: "Admin",
      email: "admin@example.com",
      role: "admin",
      created_at: futureIso,
    });
    vi.spyOn(api, "listManageEvents").mockResolvedValue([
      {
        id: "ev-1",
        code: "SUMMIT-1",
        name: "Annual Tech Summit",
        venue: "Convention Hall",
        category: "Conference",
        starts_at: futureIso,
        price: "99.00",
        available_seats: 20,
        created_at: futureIso,
        updated_at: futureIso,
      },
    ]);
    const addSeatsSpy = vi.spyOn(api, "addSeats").mockResolvedValue({
      id: "ev-1",
      code: "SUMMIT-1",
      name: "Annual Tech Summit",
      venue: "Convention Hall",
      category: "Conference",
      starts_at: futureIso,
      price: "99.00",
      available_seats: 35,
      created_at: futureIso,
      updated_at: futureIso,
    });

    render(
      <MemoryRouter>
        <AuthProvider>
          <AdminPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(await screen.findByText("Annual Tech Summit")).toBeInTheDocument();
    const seatsInput = screen.getByLabelText(/add seats for annual tech summit/i);
    await user.clear(seatsInput);
    await user.type(seatsInput, "15");
    await user.click(screen.getByRole("button", { name: /\+ add seats/i }));

    await waitFor(() => {
      expect(addSeatsSpy).toHaveBeenCalledWith("ev-1", 15);
    });
    expect(await screen.findByText(/35 seats/i)).toBeInTheDocument();
  });
});

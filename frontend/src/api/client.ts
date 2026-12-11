import type {
  AuthResponse,
  BookingItem,
  EventFormPayload,
  EventItem,
  SearchFilters,
  User,
} from "../types";

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");

function buildUrl(path: string): string {
  if (!API_BASE) {
    return path;
  }
  return `${API_BASE}${path}`;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem("auth_token");
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  let response: Response;
  try {
    response = await fetch(buildUrl(path), { ...options, headers });
  } catch {
    throw new ApiError(0, "Network error: unable to reach the server. Please try again.");
  }

  if (response.status === 204) {
    return undefined as T;
  }

  let payload: unknown = null;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    if (payload && typeof payload === "object" && "detail" in payload) {
      const detail = (payload as { detail: unknown }).detail;
      if (typeof detail === "string") {
        message = detail;
      } else if (Array.isArray(detail) && detail.length > 0) {
        const first = detail[0] as { msg?: string };
        if (first?.msg) {
          message = first.msg;
        }
      }
    }
    throw new ApiError(response.status, message);
  }

  return payload as T;
}

export const api = {
  register(payload: { name: string; email: string; password: string }): Promise<AuthResponse> {
    return request<AuthResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  login(payload: { email: string; password: string }): Promise<AuthResponse> {
    return request<AuthResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getMe(): Promise<User> {
    return request<User>("/api/auth/me");
  },

  listEvents(): Promise<EventItem[]> {
    return request<EventItem[]>("/api/events");
  },

  listManageEvents(): Promise<EventItem[]> {
    return request<EventItem[]>("/api/events/manage");
  },

  searchEvents(filters: Partial<SearchFilters>): Promise<EventItem[]> {
    const params = new URLSearchParams();
    for (const [key, value] of Object.entries(filters)) {
      if (value && value.trim()) {
        params.set(key, value.trim());
      }
    }
    const query = params.toString();
    return request<EventItem[]>(query ? `/api/events/search?${query}` : "/api/events");
  },

  createEvent(payload: EventFormPayload): Promise<EventItem> {
    return request<EventItem>("/api/events", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateEvent(eventId: string, payload: EventFormPayload): Promise<EventItem> {
    return request<EventItem>(`/api/events/${eventId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  deleteEvent(eventId: string): Promise<void> {
    return request<void>(`/api/events/${eventId}`, { method: "DELETE" });
  },

  addSeats(eventId: string, seats: number): Promise<EventItem> {
    return request<EventItem>(`/api/events/${eventId}/add-seats`, {
      method: "POST",
      body: JSON.stringify({ seats }),
    });
  },

  bookEvent(eventId: string, tickets: number): Promise<BookingItem> {
    return request<BookingItem>(`/api/events/${eventId}/book`, {
      method: "POST",
      body: JSON.stringify({ tickets }),
    });
  },

  getMyBookings(): Promise<BookingItem[]> {
    return request<BookingItem[]>("/api/bookings/me");
  },

  cancelBooking(bookingId: string): Promise<BookingItem> {
    return request<BookingItem>(`/api/bookings/${bookingId}/cancel`, {
      method: "POST",
    });
  },
};

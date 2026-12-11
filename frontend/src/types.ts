export type UserRole = "user" | "admin";

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: "bearer";
  user: User;
}

export interface EventItem {
  id: string;
  code: string;
  name: string;
  venue: string;
  category: string;
  starts_at: string;
  price: string;
  available_seats: number;
  created_at: string;
  updated_at: string;
}

export interface EventFormPayload {
  code: string;
  name: string;
  venue: string;
  category: string;
  starts_at: string;
  price: string;
  available_seats: number;
}

export interface BookingEventSummary {
  id: string;
  code: string;
  name: string;
  venue: string;
  category: string;
  starts_at: string;
  price: string;
}

export interface BookingItem {
  id: string;
  user_id: string;
  event_id: string;
  tickets: number;
  total_price: string;
  status: "confirmed" | "cancelled";
  created_at: string;
  cancelled_at: string | null;
  event: BookingEventSummary;
}

export interface SearchFilters {
  name: string;
  venue: string;
  category: string;
  start_date: string;
  end_date: string;
  min_price: string;
  max_price: string;
}

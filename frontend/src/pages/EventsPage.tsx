import { AlertCircle, CheckCircle2, Sparkles } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ApiError, api } from "../api/client";
import { EventCard } from "../components/EventCard";
import { SearchFilterBar } from "../components/SearchFilterBar";
import { useAuth } from "../context/AuthContext";
import type { EventItem, SearchFilters } from "../types";
import { formatCurrency } from "../utils/format";

const EMPTY_FILTERS: SearchFilters = {
  name: "",
  venue: "",
  category: "",
  start_date: "",
  end_date: "",
  min_price: "",
  max_price: "",
};

export function EventsPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [events, setEvents] = useState<EventItem[]>([]);
  const [filters, setFilters] = useState<SearchFilters>(EMPTY_FILTERS);
  const [loading, setLoading] = useState<boolean>(true);
  const [searching, setSearching] = useState<boolean>(false);
  const [bookingId, setBookingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const loadUpcoming = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const items = await api.listEvents();
      setEvents(items);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load events");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadUpcoming();
  }, [loadUpcoming]);

  const handleSearch = async () => {
    setSearching(true);
    setError(null);
    setSuccessMessage(null);
    try {
      const hasAnyFilter = Object.values(filters).some((v) => v.trim() !== "");
      const items = hasAnyFilter ? await api.searchEvents(filters) : await api.listEvents();
      setEvents(items);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Search failed");
    } finally {
      setSearching(false);
    }
  };

  const handleReset = () => {
    setFilters(EMPTY_FILTERS);
    setSuccessMessage(null);
    void loadUpcoming();
  };

  const handleBook = async (event: EventItem, tickets: number) => {
    setBookingId(event.id);
    setError(null);
    setSuccessMessage(null);
    try {
      const booking = await api.bookEvent(event.id, tickets);
      setEvents((prev) =>
        prev.map((item) =>
          item.id === event.id
            ? { ...item, available_seats: Math.max(0, item.available_seats - tickets) }
            : item
        )
      );
      setSuccessMessage(
        `Booking confirmed for "${event.name}" (${booking.tickets} ticket${
          booking.tickets > 1 ? "s" : ""
        }, total ${formatCurrency(booking.total_price)}).`
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to complete booking");
    } finally {
      setBookingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <section className="rounded-3xl bg-gradient-to-br from-indigo-700 via-indigo-600 to-violet-700 px-6 py-8 text-white shadow-md sm:px-8 sm:py-10">
        <div className="max-w-2xl">
          <div className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold tracking-wide uppercase">
            <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
            Live Seat Inventory
          </div>
          <h1 className="mt-3 text-3xl font-extrabold tracking-tight sm:text-4xl">
            Discover & Book Upcoming Events
          </h1>
          <p className="mt-2 text-sm text-indigo-100 sm:text-base">
            Browse conferences, workshops, concerts, and meetups with instant seat confirmation and
            transparent pricing.
          </p>
        </div>
      </section>

      <SearchFilterBar
        filters={filters}
        onChange={setFilters}
        onSearch={() => void handleSearch()}
        onReset={handleReset}
        searching={searching}
      />

      {successMessage && (
        <div
          role="status"
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-900"
        >
          <span className="flex items-center gap-2 font-medium">
            <CheckCircle2 className="h-5 w-5 text-emerald-600" aria-hidden="true" />
            {successMessage}
          </span>
          <Link
            to="/bookings"
            className="font-semibold text-emerald-800 underline hover:text-emerald-950"
          >
            View My Bookings
          </Link>
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
        >
          <span className="flex items-center gap-2 font-medium">
            <AlertCircle className="h-5 w-5 text-rose-600" aria-hidden="true" />
            {error}
          </span>
          <button
            type="button"
            onClick={() => void loadUpcoming()}
            className="rounded-md bg-rose-100 px-3 py-1 text-xs font-semibold text-rose-900 hover:bg-rose-200"
          >
            Retry
          </button>
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3" aria-busy="true">
          {[1, 2, 3].map((n) => (
            <div
              key={n}
              className="h-64 animate-pulse rounded-2xl border border-slate-200 bg-white p-5"
            >
              <div className="h-4 w-20 rounded bg-slate-200" />
              <div className="mt-4 h-6 w-3/4 rounded bg-slate-200" />
              <div className="mt-4 space-y-2">
                <div className="h-4 w-1/2 rounded bg-slate-100" />
                <div className="h-4 w-2/3 rounded bg-slate-100" />
              </div>
            </div>
          ))}
        </div>
      ) : events.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center">
          <p className="text-base font-semibold text-slate-800">
            No upcoming events match your search.
          </p>
          <p className="mt-1 text-sm text-slate-500">
            Try clearing or broadening your search filters.
          </p>
          <button
            type="button"
            onClick={handleReset}
            className="mt-4 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
          >
            Show All Upcoming Events
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard
              key={event.id}
              event={event}
              isAuthenticated={Boolean(user)}
              bookingInProgress={bookingId === event.id}
              onBook={handleBook}
              onRequireAuth={() => navigate("/login")}
            />
          ))}
        </div>
      )}
    </div>
  );
}

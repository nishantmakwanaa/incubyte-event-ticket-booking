import { AlertCircle, CheckCircle2, Pencil, Plus, Trash2 } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { ApiError, api } from "../api/client";
import { useAuth } from "../context/AuthContext";
import type { EventFormPayload, EventItem } from "../types";
import {
  formatCurrency,
  formatDateTime,
  fromLocalDateTimeInput,
  toLocalDateTimeInput,
} from "../utils/format";

interface EventDraft {
  code: string;
  name: string;
  venue: string;
  category: string;
  starts_at: string;
  price: string;
  available_seats: string;
}

const DEFAULT_DRAFT: EventDraft = {
  code: "",
  name: "",
  venue: "",
  category: "Tech",
  starts_at: "",
  price: "50.00",
  available_seats: "50",
};

export function AdminPage() {
  const { user, loading: authLoading } = useAuth();
  const [events, setEvents] = useState<EventItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draft, setDraft] = useState<EventDraft>(DEFAULT_DRAFT);
  const [seatAdditions, setSeatAdditions] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const loadEvents = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const items = await api.listManageEvents();
      setEvents(items);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load events");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!authLoading && user?.role === "admin") {
      void loadEvents();
    } else if (!authLoading) {
      setLoading(false);
    }
  }, [authLoading, user, loadEvents]);

  if (!authLoading && user?.role !== "admin") {
    return (
      <div className="mx-auto max-w-lg rounded-2xl border border-rose-200 bg-rose-50 p-8 text-center">
        <h1 className="text-xl font-bold text-rose-900">Admin Access Required</h1>
        <p className="mt-2 text-sm text-rose-800">
          You must be signed in with an administrator account to manage events.
        </p>
      </div>
    );
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setStatusMessage(null);

    if (!draft.code.trim() || !draft.name.trim() || !draft.venue.trim() || !draft.starts_at) {
      setError("Please fill out all required event fields.");
      return;
    }

    const seatsNum = Number.parseInt(draft.available_seats, 10);
    if (Number.isNaN(seatsNum) || seatsNum < 0) {
      setError("Available seats must be a whole number of 0 or more.");
      return;
    }

    const payload: EventFormPayload = {
      code: draft.code.trim(),
      name: draft.name.trim(),
      venue: draft.venue.trim(),
      category: draft.category.trim() || "General",
      starts_at: fromLocalDateTimeInput(draft.starts_at),
      price: draft.price.trim(),
      available_seats: seatsNum,
    };

    setSubmitting(true);
    try {
      if (editingId) {
        const updated = await api.updateEvent(editingId, payload);
        setEvents((prev) => prev.map((ev) => (ev.id === editingId ? updated : ev)));
        setStatusMessage(`Updated event "${updated.name}".`);
        setEditingId(null);
      } else {
        const created = await api.createEvent(payload);
        setEvents((prev) => [...prev, created]);
        setStatusMessage(`Created event "${created.name}".`);
      }
      setDraft(DEFAULT_DRAFT);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to save event");
    } finally {
      setSubmitting(false);
    }
  };

  const startEdit = (event: EventItem) => {
    setEditingId(event.id);
    setError(null);
    setStatusMessage(null);
    setDraft({
      code: event.code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      starts_at: toLocalDateTimeInput(event.starts_at),
      price: event.price,
      available_seats: String(event.available_seats),
    });
  };

  const handleDelete = async (event: EventItem) => {
    setError(null);
    setStatusMessage(null);
    try {
      await api.deleteEvent(event.id);
      setEvents((prev) => prev.filter((ev) => ev.id !== event.id));
      if (editingId === event.id) {
        setEditingId(null);
        setDraft(DEFAULT_DRAFT);
      }
      setStatusMessage(`Deleted event "${event.name}".`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to delete event");
    }
  };

  const handleAddSeats = async (event: EventItem) => {
    const raw = seatAdditions[event.id] ?? "10";
    const seats = Number.parseInt(raw, 10);
    if (Number.isNaN(seats) || seats < 1) {
      setError("Seats to add must be at least 1.");
      return;
    }

    setError(null);
    setStatusMessage(null);
    try {
      const updated = await api.addSeats(event.id, seats);
      setEvents((prev) => prev.map((ev) => (ev.id === event.id ? updated : ev)));
      setStatusMessage(`Added ${seats} seats to "${updated.name}".`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to add seats");
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Admin Event Management</h1>
        <p className="text-sm text-slate-600">
          Create events, update pricing or schedules, add seat inventory, and remove events.
        </p>
      </div>

      {statusMessage && (
        <div
          role="status"
          className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-900"
        >
          <CheckCircle2 className="h-5 w-5 text-emerald-600" aria-hidden="true" />
          {statusMessage}
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-800"
        >
          <AlertCircle className="h-5 w-5 text-rose-600" aria-hidden="true" />
          {error}
        </div>
      )}

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900">
            {editingId ? "Edit Event" : "Create New Event"}
          </h2>
          {editingId && (
            <button
              type="button"
              onClick={() => {
                setEditingId(null);
                setDraft(DEFAULT_DRAFT);
              }}
              className="text-sm font-medium text-slate-600 hover:text-slate-900"
            >
              Cancel Edit
            </button>
          )}
        </div>

        <form onSubmit={handleSubmit} className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <label htmlFor="ev-code" className="block text-xs font-semibold text-slate-600">
              Event Code
            </label>
            <input
              id="ev-code"
              type="text"
              required
              value={draft.code}
              onChange={(e) => setDraft({ ...draft, code: e.target.value })}
              placeholder="CONF-2027-01"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
            />
          </div>

          <div>
            <label htmlFor="ev-name" className="block text-xs font-semibold text-slate-600">
              Event Name
            </label>
            <input
              id="ev-name"
              type="text"
              required
              value={draft.name}
              onChange={(e) => setDraft({ ...draft, name: e.target.value })}
              placeholder="Software Craftsmanship Summit"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
            />
          </div>

          <div>
            <label htmlFor="ev-venue" className="block text-xs font-semibold text-slate-600">
              Venue
            </label>
            <input
              id="ev-venue"
              type="text"
              required
              value={draft.venue}
              onChange={(e) => setDraft({ ...draft, venue: e.target.value })}
              placeholder="Bengaluru Convention Centre"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
            />
          </div>

          <div>
            <label htmlFor="ev-category" className="block text-xs font-semibold text-slate-600">
              Category
            </label>
            <input
              id="ev-category"
              type="text"
              required
              value={draft.category}
              onChange={(e) => setDraft({ ...draft, category: e.target.value })}
              placeholder="Conference"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
            />
          </div>

          <div>
            <label htmlFor="ev-starts" className="block text-xs font-semibold text-slate-600">
              Date & Time
            </label>
            <input
              id="ev-starts"
              type="datetime-local"
              required
              value={draft.starts_at}
              onChange={(e) => setDraft({ ...draft, starts_at: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label htmlFor="ev-price" className="block text-xs font-semibold text-slate-600">
                Ticket Price ($)
              </label>
              <input
                id="ev-price"
                type="number"
                min="0"
                step="0.01"
                required
                value={draft.price}
                onChange={(e) => setDraft({ ...draft, price: e.target.value })}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
              />
            </div>

            <div>
              <label htmlFor="ev-seats" className="block text-xs font-semibold text-slate-600">
                Available Seats
              </label>
              <input
                id="ev-seats"
                type="number"
                min="0"
                step="1"
                required
                value={draft.available_seats}
                onChange={(e) => setDraft({ ...draft, available_seats: e.target.value })}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
              />
            </div>
          </div>

          <div className="sm:col-span-2 lg:col-span-3">
            <button
              type="submit"
              disabled={submitting}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-60"
            >
              <Plus className="h-4 w-4" aria-hidden="true" />
              {submitting ? "Saving..." : editingId ? "Update Event" : "Create Event"}
            </button>
          </div>
        </form>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <h2 className="text-lg font-bold text-slate-900">All Events ({events.length})</h2>

        {loading ? (
          <div className="mt-4 h-32 animate-pulse rounded-xl bg-slate-100" />
        ) : events.length === 0 ? (
          <p className="mt-4 text-sm text-slate-500">No events created yet.</p>
        ) : (
          <div className="mt-4 divide-y divide-slate-200">
            {events.map((event) => (
              <div
                key={event.id}
                data-testid={`admin-event-${event.code}`}
                className="flex flex-col justify-between gap-4 py-4 lg:flex-row lg:items-center"
              >
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-semibold text-indigo-700">
                      {event.code}
                    </span>
                    <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700">
                      {event.category}
                    </span>
                  </div>
                  <h3 className="mt-1 font-bold text-slate-900">{event.name}</h3>
                  <p className="text-sm text-slate-600">
                    {event.venue} &middot; {formatDateTime(event.starts_at)} &middot;{" "}
                    <span className="font-semibold text-slate-900">
                      {formatCurrency(event.price)}
                    </span>{" "}
                    &middot;{" "}
                    <span className="font-semibold text-emerald-700">
                      {event.available_seats} seats
                    </span>
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <div className="flex items-center gap-1.5">
                    <label htmlFor={`add-seats-${event.id}`} className="sr-only">
                      Add seats for {event.name}
                    </label>
                    <input
                      id={`add-seats-${event.id}`}
                      aria-label={`Add seats for ${event.name}`}
                      type="number"
                      min="1"
                      step="1"
                      value={seatAdditions[event.id] ?? "10"}
                      onChange={(e) =>
                        setSeatAdditions((prev) => ({ ...prev, [event.id]: e.target.value }))
                      }
                      className="w-20 rounded-lg border border-slate-300 px-2.5 py-1.5 text-center text-sm"
                    />
                    <button
                      type="button"
                      onClick={() => void handleAddSeats(event)}
                      className="rounded-lg border border-emerald-300 bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-emerald-800 hover:bg-emerald-100"
                    >
                      + Add Seats
                    </button>
                  </div>

                  <button
                    type="button"
                    onClick={() => startEdit(event)}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  >
                    <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => void handleDelete(event)}
                    className="inline-flex items-center gap-1 rounded-lg border border-rose-300 bg-rose-50 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-100"
                  >
                    <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

import { CalendarClock, MapPin, Ticket } from "lucide-react";
import { useState } from "react";
import type { EventItem } from "../types";
import { formatCurrency, formatDateTime, isPastDate } from "../utils/format";

interface EventCardProps {
  event: EventItem;
  isAuthenticated: boolean;
  bookingInProgress: boolean;
  onBook: (event: EventItem, tickets: number) => Promise<void>;
  onRequireAuth: () => void;
}

export function EventCard({
  event,
  isAuthenticated,
  bookingInProgress,
  onBook,
  onRequireAuth,
}: EventCardProps) {
  const [ticketsInput, setTicketsInput] = useState<string>("1");
  const parsedTickets = Number.parseInt(ticketsInput, 10);
  const validTickets = Number.isNaN(parsedTickets) ? 0 : parsedTickets;

  const started = isPastDate(event.starts_at);
  const soldOut = event.available_seats <= 0;
  const disabled = started || soldOut || bookingInProgress;

  const unitPrice = Number.parseFloat(event.price);
  const estimatedTotal = Number.isNaN(unitPrice) ? 0 : unitPrice * Math.max(1, validTickets);

  const handleBookClick = async () => {
    if (!isAuthenticated) {
      onRequireAuth();
      return;
    }
    if (disabled) {
      return;
    }
    const count = Math.max(1, validTickets || 1);
    setTicketsInput(String(count));
    await onBook(event, count);
  };

  let buttonLabel = "Book Tickets";
  if (started) {
    buttonLabel = "Event Started";
  } else if (soldOut) {
    buttonLabel = "Sold Out";
  } else if (bookingInProgress) {
    buttonLabel = "Booking...";
  }

  return (
    <article className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition-shadow hover:shadow-md">
      <div>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700">
            {event.category}
          </span>
          <span className="font-mono text-xs text-slate-500">{event.code}</span>
        </div>

        <h2 className="mt-3 text-lg font-bold text-slate-900">{event.name}</h2>

        <div className="mt-3 space-y-1.5 text-sm text-slate-600">
          <p className="flex items-center gap-2">
            <MapPin className="h-4 w-4 shrink-0 text-slate-400" aria-hidden="true" />
            <span>{event.venue}</span>
          </p>
          <p className="flex items-center gap-2">
            <CalendarClock className="h-4 w-4 shrink-0 text-slate-400" aria-hidden="true" />
            <span>{formatDateTime(event.starts_at)}</span>
          </p>
          <p className="flex items-center gap-2">
            <Ticket className="h-4 w-4 shrink-0 text-slate-400" aria-hidden="true" />
            <span
              className={`font-medium ${
                soldOut ? "text-rose-600" : event.available_seats <= 10 ? "text-amber-700" : "text-emerald-700"
              }`}
            >
              {soldOut ? "0 seats available" : `${event.available_seats} seats available`}
            </span>
          </p>
        </div>
      </div>

      <div className="mt-5 border-t border-slate-100 pt-4">
        <div className="flex items-baseline justify-between">
          <div>
            <span className="text-xs uppercase tracking-wide text-slate-500">Ticket Price</span>
            <p className="text-xl font-bold text-slate-900">{formatCurrency(event.price)}</p>
          </div>
          {!started && !soldOut && (
            <div className="text-right">
              <span className="text-xs text-slate-500">Total</span>
              <p className="text-sm font-semibold text-indigo-700">
                {formatCurrency(estimatedTotal)}
              </p>
            </div>
          )}
        </div>

        <div className="mt-3 flex items-center gap-2">
          <label htmlFor={`qty-${event.id}`} className="sr-only">
            Tickets for {event.name}
          </label>
          <input
            id={`qty-${event.id}`}
            aria-label={`Tickets for ${event.name}`}
            type="number"
            min={1}
            max={Math.max(1, event.available_seats)}
            step={1}
            disabled={started || soldOut}
            value={ticketsInput}
            onChange={(e) => setTicketsInput(e.target.value)}
            onBlur={() => {
              if (!validTickets || validTickets < 1) {
                setTicketsInput("1");
              }
            }}
            className="w-20 rounded-lg border border-slate-300 px-2.5 py-2 text-center text-sm font-medium text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200 disabled:bg-slate-100 disabled:text-slate-400"
          />
          <button
            type="button"
            disabled={disabled}
            onClick={handleBookClick}
            className="flex-1 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-500"
          >
            {buttonLabel}
          </button>
        </div>
      </div>
    </article>
  );
}

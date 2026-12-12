import { useCallback, useEffect, useState } from "react";
import { api, hasStarted, money, when } from "./api.js";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];
const EMPTY = { q: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "" };
const toIso = (local) => (local ? new Date(local).toISOString() : "");

export function TicketCard({ event, action }) {
  const soldOut = event.seats_available === 0;
  return (
    <article className="ticket flex overflow-hidden rounded-xl border border-line bg-white shadow-sm">
      <div className="min-w-0 flex-[3] p-4">
        <p className="text-xs font-semibold capitalize text-brand">{event.category}</p>
        <h3 className="mt-1 text-xl font-extrabold leading-tight">{event.name}</h3>
        <p className="mt-2 text-sm text-muted">{event.venue}</p>
        <p className="text-sm text-muted">{when(event.starts_at)}</p>
        <p className="mt-3 text-xs text-muted">Code {event.code}</p>
      </div>
      <div className="flex flex-1 flex-col items-center justify-between gap-2 border-l-2 border-dashed border-line bg-stub p-3 text-center">
        <div>
          <p className="font-display text-xl font-extrabold">{money(event.ticket_price)}</p>
          <p className={`text-xs font-medium ${soldOut ? "text-bad" : event.seats_available <= 10 ? "text-bad" : "text-muted"}`}>
            {soldOut ? "Sold out" : `${event.seats_available} left`}
          </p>
        </div>
        {action}
      </div>
    </article>
  );
}

function BookDialog({ event, onClose, onBooked, notify }) {
  const [count, setCount] = useState(1);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const valid = Number.isInteger(count) && count >= 1 && count <= event.seats_available;

  const confirm = async () => {
    setBusy(true);
    try {
      const b = await api.book(event.id, count);
      notify(`Booked ${b.tickets} ticket(s) for ${money(b.total_price)}`);
      onBooked();
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-20 flex items-end justify-center bg-ink/50 p-4 sm:items-center" role="dialog" aria-modal="true" aria-label={`Book ${event.name}`}>
      <div className="w-full max-w-sm rounded-xl bg-white p-6">
        <h2 className="text-2xl font-extrabold">{event.name}</h2>
        <p className="text-sm text-muted">{when(event.starts_at)} · {event.venue}</p>
        <label className="label mt-5" htmlFor="count">Number of tickets</label>
        <input id="count" type="number" min={1} max={event.seats_available} className="field" autoFocus value={count}
          onChange={(e) => { setCount(e.target.value === "" ? NaN : Number(e.target.value)); setError(""); }} />
        {!valid && <p className="mt-1 text-sm text-bad">Choose a whole number from 1 to {event.seats_available}.</p>}
        <p className="mt-4 flex justify-between text-sm"><span>Total</span><b className="font-display text-lg">{valid ? money(count * event.ticket_price) : "—"}</b></p>
        {error && <p role="alert" className="mt-3 rounded-lg bg-bad/10 px-3 py-2 text-sm text-bad">{error}</p>}
        <div className="mt-5 flex justify-end gap-2">
          <button className="btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn-primary" disabled={!valid || busy} onClick={confirm}>Confirm booking</button>
        </div>
      </div>
    </div>
  );
}

export default function Events({ notify, onAuthError }) {
  const [filters, setFilters] = useState(EMPTY);
  const [events, setEvents] = useState(null);
  const [booking, setBooking] = useState(null);
  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });

  const load = useCallback(async (f = filters) => {
    try {
      const active = Object.values(f).some(Boolean);
      setEvents(active ? await api.search({ ...f, date_from: toIso(f.date_from), date_to: toIso(f.date_to) }) : await api.events());
    } catch (err) {
      err.status === 401 ? onAuthError() : notify(err.message, "bad");
    }
  }, [filters, notify, onAuthError]);

  useEffect(() => { load(EMPTY); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <>
      <h1 className="text-4xl font-extrabold">Upcoming events</h1>
      <form onSubmit={(e) => { e.preventDefault(); load(); }} className="mt-5 grid gap-3 rounded-xl border border-line bg-white p-4 sm:grid-cols-2 lg:grid-cols-4">
        <div><label className="label" htmlFor="f-q">Name</label><input id="f-q" className="field" value={filters.q} onChange={set("q")} placeholder="Search events" /></div>
        <div><label className="label" htmlFor="f-v">Venue</label><input id="f-v" className="field" value={filters.venue} onChange={set("venue")} /></div>
        <div><label className="label" htmlFor="f-c">Category</label>
          <select id="f-c" className="field" value={filters.category} onChange={set("category")}>
            <option value="">All</option>{CATEGORIES.map((c) => <option key={c} value={c} className="capitalize">{c}</option>)}
          </select></div>
        <div className="grid grid-cols-2 gap-2">
          <div><label className="label" htmlFor="f-min">Min ₹</label><input id="f-min" type="number" min="0" className="field" value={filters.min_price} onChange={set("min_price")} /></div>
          <div><label className="label" htmlFor="f-max">Max ₹</label><input id="f-max" type="number" min="0" className="field" value={filters.max_price} onChange={set("max_price")} /></div>
        </div>
        <div><label className="label" htmlFor="f-from">From</label><input id="f-from" type="datetime-local" className="field" value={filters.date_from} onChange={set("date_from")} /></div>
        <div><label className="label" htmlFor="f-to">To</label><input id="f-to" type="datetime-local" className="field" value={filters.date_to} onChange={set("date_to")} /></div>
        <div className="flex items-end gap-2 sm:col-span-2">
          <button className="btn-primary">Search</button>
          <button type="button" className="btn-ghost" onClick={() => { setFilters(EMPTY); load(EMPTY); }}>Clear filters</button>
        </div>
      </form>

      {events === null ? <p className="mt-8 text-muted">Loading events…</p> : events.length === 0 ? (
        <p className="mt-8 rounded-xl border border-dashed border-line p-8 text-center text-muted">No events match. Try clearing a filter.</p>
      ) : (
        <div className="mt-6 grid gap-5 md:grid-cols-2">
          {events.map((ev) => {
            const disabled = ev.seats_available === 0 || hasStarted(ev.starts_at);
            return <TicketCard key={ev.id} event={ev} action={
              <button className="btn-primary w-full !px-2" disabled={disabled} onClick={() => setBooking(ev)}>
                {ev.seats_available === 0 ? "Sold out" : hasStarted(ev.starts_at) ? "Started" : "Book"}
              </button>} />;
          })}
        </div>
      )}
      {booking && <BookDialog event={booking} notify={notify} onClose={() => setBooking(null)} onBooked={() => { setBooking(null); load(); }} />}
    </>
  );
}

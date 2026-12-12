import { useCallback, useEffect, useState } from "react";
import { api, hasStarted, money, when } from "./api.js";

export default function Bookings({ notify, onAuthError }) {
  const [bookings, setBookings] = useState(null);

  const load = useCallback(async () => {
    try { setBookings(await api.myBookings()); }
    catch (err) { err.status === 401 ? onAuthError() : notify(err.message, "bad"); }
  }, [notify, onAuthError]);
  useEffect(() => { load(); }, [load]);

  const cancel = async (b) => {
    if (!window.confirm(`Cancel ${b.tickets} ticket(s) for ${b.event.name}?`)) return;
    try { await api.cancel(b.id); notify("Booking cancelled"); load(); }
    catch (err) { notify(err.message, "bad"); }
  };

  return (
    <>
      <h1 className="text-4xl font-extrabold">My bookings</h1>
      {bookings === null ? <p className="mt-6 text-muted">Loading…</p> : bookings.length === 0 ? (
        <p className="mt-6 rounded-xl border border-dashed border-line p-8 text-center text-muted">You have no bookings yet. Find an event and hit Book.</p>
      ) : (
        <ul className="mt-6 space-y-3">
          {bookings.map((b) => {
            const canCancel = b.status === "confirmed" && !hasStarted(b.event.starts_at);
            return (
              <li key={b.id} className="flex flex-wrap items-center gap-4 rounded-xl border border-line bg-white p-4">
                <div className="min-w-0 flex-1">
                  <h3 className="text-lg font-extrabold">{b.event.name}</h3>
                  <p className="text-sm text-muted">{b.event.venue} · {when(b.event.starts_at)}</p>
                  <p className="mt-1 text-sm">{b.tickets} × {money(b.unit_price)} = <b>{money(b.total_price)}</b> <span className="text-muted">· booked {when(b.booked_at)}</span></p>
                </div>
                <span className={`rounded-full px-3 py-1 text-xs font-semibold ${b.status === "confirmed" ? "bg-ok/10 text-ok" : "bg-bad/10 text-bad"}`}>
                  {b.status === "confirmed" ? "Confirmed" : "Cancelled"}
                </span>
                {canCancel && <button className="btn-danger" onClick={() => cancel(b)}>Cancel booking</button>}
              </li>
            );
          })}
        </ul>
      )}
    </>
  );
}

import { useCallback, useEffect, useState } from "react";
import { api, money, when } from "./api.js";

const BLANK = { code: "", name: "", venue: "", category: "concert", starts_at: "", ticket_price: "", seats_available: "" };
const toLocal = (iso) => { const d = new Date(iso); d.setMinutes(d.getMinutes() - d.getTimezoneOffset()); return d.toISOString().slice(0, 16); };

export default function Admin({ notify, onAuthError }) {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(BLANK);
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState("");
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const load = useCallback(async () => {
    try { setEvents(await api.events()); }
    catch (err) { err.status === 401 ? onAuthError() : notify(err.message, "bad"); }
  }, [notify, onAuthError]);
  useEffect(() => { load(); }, [load]);

  const reset = () => { setForm(BLANK); setEditingId(null); setError(""); };

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    const body = { ...form, starts_at: new Date(form.starts_at).toISOString(), ticket_price: Number(form.ticket_price) };
    try {
      if (editingId) {
        delete body.seats_available; // seats change via "Add seats" and bookings only
        await api.updateEvent(editingId, body);
        notify("Event updated");
      } else {
        await api.createEvent({ ...body, seats_available: Number(form.seats_available) });
        notify("Event added");
      }
      reset(); load();
    } catch (err) { setError(err.message); }
  };

  const edit = (ev) => {
    setEditingId(ev.id);
    setForm({ ...ev, starts_at: toLocal(ev.starts_at) });
    window.scrollTo({ top: 0, behavior: "smooth" });
  };
  const remove = async (ev) => {
    if (!window.confirm(`Delete "${ev.name}" and all its bookings?`)) return;
    try { await api.deleteEvent(ev.id); notify("Event deleted"); load(); } catch (err) { notify(err.message, "bad"); }
  };
  const addSeats = async (ev) => {
    const n = Number(window.prompt(`Seats to add to "${ev.name}"`, "10"));
    if (!n) return;
    try { await api.addSeats(ev.id, n); notify(`Added ${n} seats`); load(); } catch (err) { notify(err.message, "bad"); }
  };

  return (
    <>
      <h1 className="text-4xl font-extrabold">Manage events</h1>
      <form onSubmit={submit} className="mt-5 grid gap-3 rounded-xl border border-line bg-white p-4 sm:grid-cols-2 lg:grid-cols-3">
        <h2 className="text-xl font-extrabold sm:col-span-2 lg:col-span-3">{editingId ? "Edit event" : "Add an event"}</h2>
        {[["code", "Event code"], ["name", "Name"], ["venue", "Venue"]].map(([k, l]) => (
          <div key={k}><label className="label" htmlFor={`a-${k}`}>{l}</label><input id={`a-${k}`} className="field" required value={form[k]} onChange={set(k)} /></div>
        ))}
        <div><label className="label" htmlFor="a-cat">Category</label>
          <input id="a-cat" list="cats" className="field" required value={form.category} onChange={set("category")} />
          <datalist id="cats"><option value="concert" /><option value="conference" /><option value="sports" /><option value="theatre" /></datalist></div>
        <div><label className="label" htmlFor="a-start">Date and time</label><input id="a-start" type="datetime-local" className="field" required value={form.starts_at} onChange={set("starts_at")} /></div>
        <div><label className="label" htmlFor="a-price">Ticket price (₹)</label><input id="a-price" type="number" min="0" step="1" className="field" required value={form.ticket_price} onChange={set("ticket_price")} /></div>
        {!editingId && <div><label className="label" htmlFor="a-seats">Seats available</label><input id="a-seats" type="number" min="0" step="1" className="field" required value={form.seats_available} onChange={set("seats_available")} /></div>}
        {error && <p role="alert" className="rounded-lg bg-bad/10 px-3 py-2 text-sm text-bad sm:col-span-2 lg:col-span-3">{error}</p>}
        <div className="flex gap-2 sm:col-span-2 lg:col-span-3">
          <button className="btn-primary">{editingId ? "Save changes" : "Add event"}</button>
          {editingId && <button type="button" className="btn-ghost" onClick={reset}>Cancel edit</button>}
        </div>
      </form>

      <div className="mt-6 overflow-x-auto rounded-xl border border-line bg-white">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-line text-muted"><tr>{["Code", "Event", "When", "Price", "Seats", ""].map((h) => <th key={h} className="px-4 py-3 font-semibold">{h}</th>)}</tr></thead>
          <tbody>
            {events.length === 0 && <tr><td colSpan={6} className="px-4 py-6 text-center text-muted">No upcoming events. Add one above.</td></tr>}
            {events.map((ev) => (
              <tr key={ev.id} className="border-b border-line last:border-0">
                <td className="px-4 py-3">{ev.code}</td>
                <td className="px-4 py-3"><b>{ev.name}</b><br /><span className="text-muted">{ev.venue} · {ev.category}</span></td>
                <td className="px-4 py-3">{when(ev.starts_at)}</td>
                <td className="px-4 py-3">{money(ev.ticket_price)}</td>
                <td className="px-4 py-3">{ev.seats_available}</td>
                <td className="whitespace-nowrap px-4 py-3 text-right">
                  <button className="btn-ghost mr-1" onClick={() => addSeats(ev)}>Add seats</button>
                  <button className="btn-ghost mr-1" onClick={() => edit(ev)}>Edit</button>
                  <button className="btn-danger" onClick={() => remove(ev)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}

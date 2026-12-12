// Thin fetch wrapper: attaches the JWT and surfaces API error messages.
const BASE = import.meta.env.VITE_API_URL || "";

let token = localStorage.getItem("token");
export const setToken = (t) => {
  token = t;
  t ? localStorage.setItem("token", t) : localStorage.removeItem("token");
};

function message(detail) {
  if (Array.isArray(detail)) return detail.map((d) => `${d.loc?.slice(1).join(".") || "input"}: ${d.msg}`).join("; ");
  return detail || "Something went wrong";
}

async function request(path, { method = "GET", body, params } = {}) {
  const qs = params ? "?" + new URLSearchParams(Object.entries(params).filter(([, v]) => v !== "" && v != null)) : "";
  const res = await fetch(`${BASE}/api${path}${qs}`, {
    method,
    headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(message(data.detail));
    err.status = res.status;
    throw err;
  }
  return data;
}

export const api = {
  register: (b) => request("/auth/register", { method: "POST", body: b }),
  login: (b) => request("/auth/login", { method: "POST", body: b }),
  events: () => request("/events"),
  search: (params) => request("/events/search", { params }),
  createEvent: (b) => request("/events", { method: "POST", body: b }),
  updateEvent: (id, b) => request(`/events/${id}`, { method: "PUT", body: b }),
  deleteEvent: (id) => request(`/events/${id}`, { method: "DELETE" }),
  addSeats: (id, seats) => request(`/events/${id}/add-seats`, { method: "POST", body: { seats } }),
  book: (id, tickets) => request(`/events/${id}/book`, { method: "POST", body: { tickets } }),
  myBookings: () => request("/bookings/me"),
  cancel: (id) => request(`/bookings/${id}/cancel`, { method: "POST" }),
};

export const money = (n) => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n);
export const when = (iso) =>
  new Date(iso).toLocaleString("en-IN", { weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });
export const hasStarted = (iso) => new Date(iso) <= new Date();

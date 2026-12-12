import { useCallback, useEffect, useState } from "react";
import { setToken } from "./api.js";
import AuthPage from "./AuthPage.jsx";
import Events from "./Events.jsx";
import Bookings from "./Bookings.jsx";
import Admin from "./Admin.jsx";

export default function App() {
  const [user, setUser] = useState(() => JSON.parse(localStorage.getItem("user") || "null"));
  const [tab, setTab] = useState("events");
  const [toast, setToast] = useState(null);

  const notify = useCallback((text, kind = "ok") => setToast({ text, kind }), []);
  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => setToast(null), 4000);
    return () => clearTimeout(t);
  }, [toast]);

  const signIn = ({ access_token, user }) => {
    setToken(access_token);
    localStorage.setItem("user", JSON.stringify(user));
    setUser(user);
    setTab("events");
  };
  const signOut = useCallback(() => {
    setToken(null);
    localStorage.removeItem("user");
    setUser(null);
  }, []);

  if (!user) return <AuthPage onSignIn={signIn} />;

  const tabs = [["events", "Events"], ["bookings", "My bookings"], ...(user.role === "admin" ? [["admin", "Manage"]] : [])];
  const shared = { notify, onAuthError: signOut };

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-10 border-b border-line bg-paper/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
          <span className="font-display text-xl font-extrabold text-brand">Stubhub Lite</span>
          <nav className="flex gap-1" aria-label="Main">
            {tabs.map(([id, label]) => (
              <button key={id} onClick={() => setTab(id)} aria-current={tab === id ? "page" : undefined}
                className={`rounded-lg px-3 py-1.5 text-sm font-semibold ${tab === id ? "bg-ink text-white" : "text-muted hover:text-ink"}`}>
                {label}
              </button>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-3 text-sm">
            <span className="text-muted">{user.name}{user.role === "admin" && " (admin)"}</span>
            <button className="btn-ghost" onClick={signOut}>Log out</button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8">
        {tab === "events" && <Events {...shared} />}
        {tab === "bookings" && <Bookings {...shared} />}
        {tab === "admin" && user.role === "admin" && <Admin {...shared} />}
      </main>

      {toast && (
        <div role="status" className={`fixed bottom-5 left-1/2 z-30 -translate-x-1/2 rounded-lg px-4 py-3 text-sm font-medium text-white shadow-lg ${toast.kind === "ok" ? "bg-ok" : "bg-bad"}`}>
          {toast.text}
        </div>
      )}
    </div>
  );
}

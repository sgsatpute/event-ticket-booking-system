import { useState } from "react";
import { api } from "./api.js";

export default function AuthPage({ onSignIn }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "register") await api.register(form);
      onSignIn(await api.login({ email: form.email, password: form.password }));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <section className="flex flex-col justify-center bg-brand p-10 text-white lg:p-16">
        <h1 className="max-w-md text-5xl font-extrabold leading-[1.05] sm:text-6xl">Your seat is waiting.</h1>
        <p className="mt-5 max-w-sm text-lg text-white/80">Browse concerts, conferences, matches and plays. Pick your seats and book in seconds.</p>
      </section>
      <section className="flex items-center justify-center p-6">
        <form onSubmit={submit} className="w-full max-w-sm space-y-4">
          <h2 className="text-3xl font-extrabold">{mode === "login" ? "Log in" : "Create your account"}</h2>
          {mode === "register" && (
            <div><label className="label" htmlFor="name">Name</label>
              <input id="name" className="field" required value={form.name} onChange={set("name")} autoComplete="name" /></div>
          )}
          <div><label className="label" htmlFor="email">Email</label>
            <input id="email" type="email" className="field" required value={form.email} onChange={set("email")} autoComplete="email" /></div>
          <div><label className="label" htmlFor="password">Password</label>
            <input id="password" type="password" minLength={6} className="field" required value={form.password} onChange={set("password")}
              autoComplete={mode === "login" ? "current-password" : "new-password"} />
            {mode === "register" && <p className="mt-1 text-xs text-muted">At least 6 characters.</p>}</div>
          {error && <p role="alert" className="rounded-lg bg-bad/10 px-3 py-2 text-sm text-bad">{error}</p>}
          <button className="btn-primary w-full" disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Log in" : "Sign up"}</button>
          <p className="text-sm text-muted">
            {mode === "login" ? "New here?" : "Already have an account?"}{" "}
            <button type="button" className="font-semibold text-brand underline" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
              {mode === "login" ? "Create an account" : "Log in"}
            </button>
          </p>
        </form>
      </section>
    </div>
  );
}

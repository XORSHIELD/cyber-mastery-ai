"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import PasswordStrength from "@/components/PasswordStrength";
import { ApiError, login, register } from "@/lib/api";
import { useAuth } from "@/lib/auth";

const input =
  "w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-800";

export default function LoginPage() {
  const router = useRouter();
  const { signIn, user } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [level, setLevel] = useState("beginner");
  const [career, setCareer] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (user) {
    router.replace("/");
    return <p className="text-slate-600 dark:text-slate-400">Signed in — returning to dashboard…</p>;
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (mode === "register") {
        const res = await register(email.trim(), password, displayName.trim(), level, career);
        const params = new URLSearchParams({ email: email.trim() });
        if (res.email_delivery) params.set("delivery", res.email_delivery);
        if (res.email_detail) params.set("detail", res.email_detail);
        router.replace(`/verify?${params.toString()}`);
        return;
      }
      const res = await login(email.trim(), password);
      await signIn(res.access_token);
      router.replace("/");
    } catch (err) {
      const message = err instanceof ApiError ? err.message : "Sign-in failed. Try again.";
      if (mode === "login" && /verify/i.test(message)) {
        router.replace(`/verify?email=${encodeURIComponent(email.trim())}`);
        return;
      }
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-md">
      <h1 className="text-2xl font-bold tracking-tight">
        {mode === "login" ? "Sign in" : "Create account"}
      </h1>
      <p className="mt-1 text-slate-600 dark:text-slate-400">
        {mode === "login"
          ? "Welcome back to your mastery dashboard."
          : "One account tracks progress, streaks and weak areas."}
      </p>
      <form
        onSubmit={submit}
        className="mt-4 flex flex-col gap-3 rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900"
      >
        <label className="flex flex-col gap-1 text-sm font-medium">
          Email
          <input
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={input}
          />
        </label>
        <label className="flex flex-col gap-1 text-sm font-medium">
          Password{mode === "register" ? " (min 8 characters)" : ""}
          <input
            type="password"
            required
            minLength={mode === "register" ? 8 : 1}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={input}
          />
        </label>
        {mode === "register" && <PasswordStrength password={password} />}
        {mode === "register" && (
          <label className="flex flex-col gap-1 text-sm font-medium">
            Display name
            <input
              type="text"
              maxLength={80}
              autoComplete="nickname"
              value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
              className={input}
            />
          </label>
        )}
        {mode === "register" && (
          <label className="flex flex-col gap-1 text-sm font-medium">
            Experience level
            <select value={level} onChange={(e) => setLevel(e.target.value)} className={input}>
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </label>
        )}
        {mode === "register" && (
          <label className="flex flex-col gap-1 text-sm font-medium">
            Career interest
            <select value={career} onChange={(e) => setCareer(e.target.value)} className={input}>
              <option value="">Undecided / exploring</option>
              <option value="SOC Analyst">SOC Analyst</option>
              <option value="Cloud Security">Cloud Security</option>
              <option value="Penetration Testing">Penetration Testing</option>
              <option value="GRC">GRC</option>
              <option value="AI Security">AI Security</option>
            </select>
          </label>
        )}
        {error && (
          <p role="alert" className="text-sm font-medium text-red-700 dark:text-red-400">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={busy}
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-60"
        >
          {busy ? "Working…" : mode === "login" ? "Sign in" : "Create account"}
        </button>
        <button
          type="button"
          onClick={() => setMode(mode === "login" ? "register" : "login")}
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          {mode === "login"
            ? "New here? Create an account"
            : "Have an account? Sign in"}
        </button>
      </form>
    </div>
  );
}

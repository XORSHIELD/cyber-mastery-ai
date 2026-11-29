"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import { ApiError, changePassword, deleteAccount, updateProfile } from "@/lib/api";

const input =
  "w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-900";

const CAREERS = ["", "SOC Analyst", "Cloud Security", "Penetration Testing", "GRC", "AI Security"];

export default function ProfilePage() {
  const { token, user, loading, refresh, signOut } = useAuth();
  const router = useRouter();
  const [displayName, setDisplayName] = useState(user?.display_name ?? "");
  const [level, setLevel] = useState(user?.level ?? "beginner");
  const [career, setCareer] = useState(user?.career_path ?? "");
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [currentPw, setCurrentPw] = useState("");
  const [newPw, setNewPw] = useState("");
  const [pwMsg, setPwMsg] = useState<string | null>(null);
  const [pwError, setPwError] = useState<string | null>(null);

  useEffect(() => {
    if (user) {
      setDisplayName(user.display_name);
      setLevel(user.level);
      setCareer(user.career_path);
    }
  }, [user?.email]);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token || !user) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Profile</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to view and update your profile.
        </p>
        <Link
          href="/login"
          className="mt-4 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          Sign in
        </Link>
      </div>
    );
  }

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSaved(false);
    setBusy(true);
    try {
      await updateProfile(token, {
        display_name: displayName.trim(),
        level,
        career_path: career,
      });
      await refresh();
      setSaved(true);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save profile.");
    } finally {
      setBusy(false);
    }
  };

  const changePw = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwError(null);
    setPwMsg(null);
    setBusy(true);
    try {
      await changePassword(token, { current_password: currentPw, new_password: newPw });
      setPwMsg("Password changed.");
      setCurrentPw("");
      setNewPw("");
    } catch (err) {
      setPwError(err instanceof ApiError ? err.message : "Could not change password.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto flex max-w-xl flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Profile</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {user.email} · {user.role} · {user.xp} XP · {user.streak_count}-day streak
        </p>
      </div>
      <form
        onSubmit={save}
        className="flex flex-col gap-3 rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900"
      >
        <h2 className="text-base font-semibold">Account details</h2>
        <label className="flex flex-col gap-1 text-sm font-medium">
          Display name
          <input
            type="text"
            maxLength={80}
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            className={input}
          />
        </label>
        <label className="flex flex-col gap-1 text-sm font-medium">
          Experience level
          <select value={level} onChange={(e) => setLevel(e.target.value)} className={input}>
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm font-medium">
          Career interest
          <select value={career} onChange={(e) => setCareer(e.target.value)} className={input}>
            {CAREERS.map((c) => (
              <option key={c} value={c}>
                {c || "Undecided / exploring"}
              </option>
            ))}
          </select>
        </label>
        {error && <p role="alert" className="text-sm font-medium text-red-700 dark:text-red-400">{error}</p>}
        {saved && <p className="text-sm font-medium text-teal-700 dark:text-teal-400">Saved.</p>}
        <button
          type="submit"
          disabled={busy}
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-60"
        >
          {busy ? "Saving…" : "Save profile"}
        </button>
      </form>
      <form
        onSubmit={changePw}
        className="flex flex-col gap-3 rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900"
      >
        <h2 className="text-base font-semibold">Change password</h2>
        <label className="flex flex-col gap-1 text-sm font-medium">
          Current password
          <input
            type="password"
            required
            autoComplete="current-password"
            value={currentPw}
            onChange={(e) => setCurrentPw(e.target.value)}
            className={input}
          />
        </label>
        <label className="flex flex-col gap-1 text-sm font-medium">
          New password (min 8 characters)
          <input
            type="password"
            required
            minLength={8}
            autoComplete="new-password"
            value={newPw}
            onChange={(e) => setNewPw(e.target.value)}
            className={input}
          />
        </label>
        {pwError && <p role="alert" className="text-sm font-medium text-red-700 dark:text-red-400">{pwError}</p>}
        {pwMsg && <p className="text-sm font-medium text-teal-700 dark:text-teal-400">{pwMsg}</p>}
        <button
          type="submit"
          disabled={busy}
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-60"
        >
          {busy ? "Working…" : "Change password"}
        </button>
      </form>
      <div className="rounded-lg border border-red-300 bg-white p-5 dark:border-red-800 dark:bg-slate-900">
        <h2 className="text-base font-semibold text-red-700 dark:text-red-400">Delete account</h2>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          Permanently erases your profile, progress, attempts, and transcripts.
          This cannot be undone.
        </p>
        <button
          type="button"
          disabled={busy}
          onClick={() => {
            if (!window.confirm("Delete your account and all learning data?")) return;
            setBusy(true);
            deleteAccount(token)
              .then(() => {
                signOut();
                router.replace("/");
              })
              .catch((err: unknown) =>
                setPwError(err instanceof ApiError ? err.message : "Delete failed."),
              )
              .finally(() => setBusy(false));
          }}
          className="mt-3 rounded-md border border-red-600 px-4 py-2 text-sm font-semibold text-red-700 hover:bg-red-50 disabled:opacity-60 dark:text-red-400 dark:hover:bg-red-950"
        >
          Delete my account
        </button>
      </div>
    </div>
  );
}

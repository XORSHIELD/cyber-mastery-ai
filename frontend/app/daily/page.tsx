"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import ChallengeRunner from "@/components/ChallengeRunner";
import { useAuth } from "@/lib/auth";
import { ApiError, getDaily, type DailyPack } from "@/lib/api";

export default function DailyPage() {
  const { token, loading } = useAuth();
  const [pack, setPack] = useState<DailyPack | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [practising, setPractising] = useState(false);

  useEffect(() => {
    if (!token) return;
    getDaily(token)
      .then(setPack)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load today's challenge."),
      );
  }, [token]);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Daily challenge</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to take today&apos;s challenge and keep your streak alive.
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
  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load challenge</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
      </div>
    );
  }
  if (!pack) {
    return <p className="text-slate-600 dark:text-slate-400">Loading today&apos;s challenge…</p>;
  }

  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Daily challenge</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {pack.day} — {pack.questions.length} questions. Same set for everyone, new every day.
        </p>
      </div>
      {pack.completed && !practising ? (
        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
          <p className="font-semibold text-teal-700 dark:text-teal-400">
            Completed — streak protected. Well done.
          </p>
          <button
            type="button"
            onClick={() => setPractising(true)}
            className="mt-3 rounded-md border border-slate-300 px-4 py-2 text-sm font-medium hover:bg-slate-100 dark:border-slate-600 dark:hover:bg-slate-800"
          >
            Practise again (no extra streak)
          </button>
        </div>
      ) : (
        <ChallengeRunner
          token={token}
          mode="daily"
          period={pack.day}
          periodKey="day"
          pack={pack}
          doneBlurb="Submitting records today's completion, XP, and streak."
        />
      )}
    </div>
  );
}

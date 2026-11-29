"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import ChallengeRunner from "@/components/ChallengeRunner";
import { useAuth } from "@/lib/auth";
import { ApiError, getWeekly, type WeeklyPack } from "@/lib/api";

export default function WeeklyPage() {
  const { token, loading } = useAuth();
  const [pack, setPack] = useState<WeeklyPack | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [practising, setPractising] = useState(false);

  useEffect(() => {
    if (!token) return;
    getWeekly(token)
      .then(setPack)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load this week's challenge."),
      );
  }, [token]);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Weekly challenge</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to take this week&apos;s 12-question challenge.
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
    return <p className="text-slate-600 dark:text-slate-400">Loading this week&apos;s challenge…</p>;
  }

  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Weekly challenge</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Week {pack.week} — {pack.questions.length} questions, same set for everyone.
        </p>
      </div>
      {pack.completed && !practising ? (
        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
          <p className="font-semibold text-teal-700 dark:text-teal-400">
            Completed for this week. Well done.
          </p>
          <button
            type="button"
            onClick={() => setPractising(true)}
            className="mt-3 rounded-md border border-slate-300 px-4 py-2 text-sm font-medium hover:bg-slate-100 dark:border-slate-600 dark:hover:bg-slate-800"
          >
            Practise again
          </button>
        </div>
      ) : (
        <ChallengeRunner
          token={token}
          mode="weekly"
          period={pack.week}
          periodKey="week"
          pack={pack}
          doneBlurb="Submitting records this week's completion and bonus XP."
        />
      )}
    </div>
  );
}

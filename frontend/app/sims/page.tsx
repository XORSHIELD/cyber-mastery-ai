"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import { ApiError, getAttempts, getSims, type SimSummary } from "@/lib/api";

export default function SimsPage() {
  const { token } = useAuth();
  const [sims, setSims] = useState<SimSummary[] | null>(null);
  const [plays, setPlays] = useState<Record<string, number>>({});
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getSims()
      .then(setSims)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load simulations."),
      );
  }, []);

  useEffect(() => {
    if (!token) return;
    getAttempts(token)
      .then((list) => {
        const counts: Record<string, number> = {};
        for (const a of list) {
          if (a.mode === "sim" && a.title) {
            counts[a.title] = (counts[a.title] ?? 0) + 1;
          }
        }
        setPlays(counts);
      })
      .catch(() => {});
  }, [token]);

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load simulations</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
      </div>
    );
  }

  if (!sims) {
    return <p className="text-slate-600 dark:text-slate-400">Loading simulations…</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Practical simulator</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {sims.length} realistic incident scenarios. Everything is simulated —
          no real systems, no real targets.
        </p>
      </div>
      <ul className="grid gap-3 md:grid-cols-2">
        {[...sims]
          .sort((a, b) => (plays[a.slug] ?? 0) - (plays[b.slug] ?? 0))
          .map((s) => {
            const n = plays[s.slug] ?? 0;
            return (
              <li
                key={s.slug}
                className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
              >
                <p className="text-xs font-semibold uppercase tracking-wide text-cyan-700 dark:text-cyan-400">
                  {s.category}
                </p>
                <Link
                  href={`/sims/${s.slug}`}
                  className="mt-1 block font-semibold text-cyan-700 underline dark:text-cyan-400"
                >
                  {s.title}
                </Link>
                <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{s.briefing}…</p>
                <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">
                  {s.steps} steps · {s.max_points} points
                  {token && (n === 0 ? " · New" : ` · Played ${n}×`)}
                </p>
              </li>
            );
          })}
      </ul>
    </div>
  );
}

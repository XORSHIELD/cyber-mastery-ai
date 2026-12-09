"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError, getAcademyLabs, type AcademyLab } from "@/lib/api";

export default function AcademyLabsPage() {
  const [labs, setLabs] = useState<AcademyLab[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getAcademyLabs()
      .then(setLabs)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load labs."),
      );
  }, []);

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load the labs</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
      </div>
    );
  }

  if (!labs) {
    return <p className="text-slate-600 dark:text-slate-400">Loading practical labs…</p>;
  }

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link
          href="/academy"
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          ← Academy
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">Practical labs</h1>
        <p className="mt-1 max-w-2xl text-slate-600 dark:text-slate-400">
          {labs.length} guided networking laboratories — Nmap, Wireshark, DNS,
          TCP analysis and full enumeration. Every lab is graded with a
          debrief, earns XP, and counts toward your leaderboard position.
        </p>
        <p className="mt-1 max-w-2xl text-sm font-medium text-slate-700 dark:text-slate-300">
          Lab rule: only scan systems you own or have written permission to
          test. Unauthorised scanning can be a criminal offence.
        </p>
      </div>
      <ol className="grid gap-3 md:grid-cols-2">
        {labs.map((lab, i) => (
          <li
            key={lab.slug}
            className="flex flex-col rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
          >
            <p className="font-mono text-xs font-semibold uppercase tracking-widest text-violet-700 dark:text-violet-400">
              Lab {String(i + 1).padStart(2, "0")} · {lab.steps} steps ·{" "}
              {lab.max_points} points
            </p>
            <Link
              href={`/sims/${lab.slug}`}
              className="mt-1 font-semibold text-cyan-700 underline dark:text-cyan-400"
            >
              {lab.title}
            </Link>
            <p className="mt-1 flex-1 text-sm text-slate-600 dark:text-slate-400">
              {lab.briefing}
            </p>
            <Link
              href={`/sims/${lab.slug}`}
              className="mt-3 inline-block self-start rounded-md bg-violet-700 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-800"
            >
              Start lab
            </Link>
          </li>
        ))}
      </ol>
    </div>
  );
}

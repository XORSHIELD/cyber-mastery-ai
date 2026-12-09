"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import ProgressCharts from "@/components/ProgressCharts";
import { useAuth } from "@/lib/auth";
import { ApiError, getAcademyReport, type AcademyReport } from "@/lib/api";

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <p className="font-mono text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
        {label}
      </p>
      <p className="mt-1 text-2xl font-bold tabular-nums">{value}</p>
    </div>
  );
}

export default function AcademyReportPage() {
  const { token } = useAuth();
  const [report, setReport] = useState<AcademyReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!token) return;
    setError(null);
    try {
      setReport(await getAcademyReport(token));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not load the report.");
    }
  }, [token]);

  useEffect(() => {
    void load();
  }, [load]);

  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Your academy report needs a sign-in</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          <Link href="/login" className="font-medium text-cyan-700 underline dark:text-cyan-400">
            Sign in
          </Link>{" "}
          to see your mastery, exams and retention.
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load the report</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
        <button
          type="button"
          onClick={() => void load()}
          className="mt-4 rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!report) {
    return <p className="text-slate-600 dark:text-slate-400">Loading your report…</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <Link href="/academy" className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400">
          ← Academy
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">Academy report</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Mastery, examinations, retention and where to focus next.
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Academy mastery" value={`${report.mastery}%`} />
        <Stat label="Academy rank" value={report.rank_title} />
        <Stat label="Exams passed" value={`${report.exams_passed}/6`} />
        <Stat label="Flashcards due" value={String(report.flash_due)} />
      </div>

      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Mastery by level</h2>
        <ProgressCharts
          data={report.levels.map((l) => ({
            category: `L${l.level}`,
            mastery: l.mastery,
            topics: l.topics,
          }))}
        />
      </section>

      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Levels and examinations</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase tracking-wider text-slate-500 dark:border-slate-700 dark:text-slate-400">
                <th className="px-2 py-2">Level</th>
                <th className="px-2 py-2 text-right">Mastery</th>
                <th className="px-2 py-2 text-right">Best exam</th>
                <th className="px-2 py-2">Certificate</th>
              </tr>
            </thead>
            <tbody>
              {report.levels.map((l) => {
                const cert = report.certificates.find((c) => c.level === l.level);
                return (
                  <tr key={l.level} className="border-b border-slate-100 last:border-0 dark:border-slate-800">
                    <td className="px-2 py-2 font-medium">
                      L{l.level} — {l.title}
                    </td>
                    <td className="px-2 py-2 text-right tabular-nums">{l.mastery}%</td>
                    <td className="px-2 py-2 text-right tabular-nums">
                      {l.best_exam === null ? "—" : `${l.best_exam}%`}
                      {l.passed && (
                        <span className="ml-2 rounded-full bg-teal-700 px-2 py-0.5 text-xs font-semibold text-white">
                          Passed
                        </span>
                      )}
                    </td>
                    <td className="px-2 py-2 font-mono text-xs font-bold text-violet-700 dark:text-violet-400">
                      {cert ? cert.verify_id : "—"}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <Link
          href="/academy/exams"
          className="mt-3 inline-block rounded-md bg-violet-700 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-800"
        >
          Go to examinations
        </Link>
      </section>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h2 className="mb-2 text-base font-semibold">Focus next (weak topics)</h2>
          {report.weak.length === 0 ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              No weak academy topics — practise to keep it that way.
            </p>
          ) : (
            <ul className="list-inside list-disc text-sm text-slate-700 dark:text-slate-300">
              {report.weak.map((w) => (
                <li key={w}>{w}</li>
              ))}
            </ul>
          )}
        </section>
        <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h2 className="mb-2 text-base font-semibold">Strong topics (80%+ mastery)</h2>
          {report.strong.length === 0 ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Nothing at 80% yet — your strengths will appear here.
            </p>
          ) : (
            <ul className="list-inside list-disc text-sm text-slate-700 dark:text-slate-300">
              {report.strong.map((w) => (
                <li key={w}>{w}</li>
              ))}
            </ul>
          )}
        </section>
      </div>

      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-2 text-base font-semibold">Retention</h2>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          {report.flash_reviewed} protocols in spaced repetition ·{" "}
          {report.flash_due} due now. High quiz scores fade without review —
          clear your due cards to convert scores into lasting memory.
        </p>
        <Link
          href="/academy/flashcards"
          className="mt-3 inline-block rounded-md border border-violet-700 px-4 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
        >
          Review flashcards
        </Link>
      </section>
    </div>
  );
}

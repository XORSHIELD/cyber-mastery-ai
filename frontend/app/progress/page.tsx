"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import ProgressCharts, { type CategoryDatum } from "@/components/ProgressCharts";
import ScoreTrend from "@/components/ScoreTrend";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  getMonthly,
  getOverview,
  type MonthlyReport,
  type Overview,
} from "@/lib/api";

function MonthlyCard({ token }: { token: string }) {
  const [report, setReport] = useState<MonthlyReport | null>(null);

  useEffect(() => {
    getMonthly(token)
      .then(setReport)
      .catch(() => setReport(null));
  }, [token]);

  if (!report) {
    return (
      <p className="text-sm text-slate-600 dark:text-slate-400">
        No activity this month yet.
      </p>
    );
  }
  return (
    <div className="text-sm">
      <p className="text-slate-700 dark:text-slate-300">
        {report.month}: {report.attempts} attempts · {report.questions} questions ·{" "}
        {report.avg_score}% average · +{report.xp_earned} XP · {report.active_days}{" "}
        active days
      </p>
      <div className="mt-2 grid gap-2 md:grid-cols-2">
        <div>
          <p className="font-semibold">Focus areas</p>
          {report.weak.length === 0 ? (
            <p className="text-slate-500 dark:text-slate-400">None flagged.</p>
          ) : (
            <ul className="list-inside list-disc text-slate-600 dark:text-slate-400">
              {report.weak.map((w) => (
                <li key={w.slug}>
                  <Link
                    href={`/topics/${w.slug}`}
                    className="font-medium text-cyan-700 underline dark:text-cyan-400"
                  >
                    {w.title}
                  </Link>{" "}
                  {(w.accuracy * 100).toFixed(0)}%
                </li>
              ))}
            </ul>
          )}
        </div>
        <div>
          <p className="font-semibold">Strengths</p>
          {report.strong.length === 0 ? (
            <p className="text-slate-500 dark:text-slate-400">None yet.</p>
          ) : (
            <ul className="list-inside list-disc text-slate-600 dark:text-slate-400">
              {report.strong.map((s) => (
                <li key={s.slug}>
                  <Link
                    href={`/topics/${s.slug}`}
                    className="font-medium text-cyan-700 underline dark:text-cyan-400"
                  >
                    {s.title}
                  </Link>{" "}
                  {s.mastery}%
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}

export default function ProgressPage() {
  const { token, user, loading: authLoading } = useAuth();
  const [overview, setOverview] = useState<Overview | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    getOverview(token)
      .then(setOverview)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load progress."),
      );
  }, [token]);

  if (authLoading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }

  if (!user || !token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Sign in to see progress</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Per-topic accuracy, mastery and revision dates live here.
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
        <h1 className="text-xl font-bold">Could not load progress</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
      </div>
    );
  }

  if (!overview) {
    return <p className="text-slate-600 dark:text-slate-400">Loading progress…</p>;
  }

  const chartData: CategoryDatum[] = Object.entries(overview.by_category).map(
    ([category, v]) => ({ category, mastery: v.mastery, topics: v.topics }),
  );
  const accuracy =
    overview.totals.questions > 0
      ? `${((overview.totals.points / overview.totals.questions) * 100).toFixed(1)}%`
      : "—";
  const avgSecs = Math.round(overview.totals.avg_duration);
  const avgTime = `${Math.floor(avgSecs / 60)}m ${avgSecs % 60}s`;
  const trend = overview.totals.trend_pp;
  const trendText =
    trend === null ? "trend: —" : `trend: ${trend > 0 ? "+" : ""}${trend} pts`;

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Progress analytics</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {overview.totals.attempts} attempts · {overview.totals.questions}{" "}
          questions · {accuracy} overall accuracy · {avgTime} avg time ·{" "}
          {trendText}
        </p>
      </div>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Score trend</h2>
        <ScoreTrend data={overview.score_history} />
      </section>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Monthly report</h2>
        <MonthlyCard token={token} />
      </section>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Badges</h2>
        {overview.badges.length === 0 ? (
          <p className="text-sm text-slate-600 dark:text-slate-400">
            No badges yet — complete your first set to earn one.
          </p>
        ) : (
          <ul className="flex flex-wrap gap-2">
            {overview.badges.map((b) => (
              <li
                key={b.slug}
                className="rounded-full bg-cyan-700 px-3 py-1 text-sm font-medium text-white"
              >
                {b.name}
              </li>
            ))}
          </ul>
        )}
      </section>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Mastery by category</h2>
        <ProgressCharts data={chartData} />
      </section>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Per-topic detail</h2>
        {overview.topics.length === 0 ? (
          <p className="text-sm text-slate-600 dark:text-slate-400">
            No topics attempted yet.{" "}
            <Link href="/topics" className="font-medium text-cyan-700 underline dark:text-cyan-400">
              Start learning
            </Link>
            .
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-700">
                  <th className="py-2 pr-4 font-semibold">Topic</th>
                  <th className="py-2 pr-4 font-semibold">Seen</th>
                  <th className="py-2 pr-4 font-semibold">Accuracy</th>
                  <th className="py-2 pr-4 font-semibold">Mastery</th>
                  <th className="py-2 font-semibold">Next review</th>
                </tr>
              </thead>
              <tbody>
                {overview.topics.map((t) => (
                  <tr
                    key={t.slug}
                    className="border-b border-slate-100 last:border-0 dark:border-slate-800"
                  >
                    <td className="py-2 pr-4">
                      <Link
                        href={`/topics/${t.slug}`}
                        className="font-medium text-cyan-700 underline dark:text-cyan-400"
                      >
                        {t.title}
                      </Link>
                      {t.weak && (
                        <span className="ml-2 rounded bg-amber-100 px-1.5 py-0.5 text-xs font-semibold text-amber-900 dark:bg-amber-900 dark:text-amber-100">
                          weak
                        </span>
                      )}
                    </td>
                    <td className="py-2 pr-4">{t.seen}</td>
                    <td className="py-2 pr-4">{(t.accuracy * 100).toFixed(0)}%</td>
                    <td className="py-2 pr-4">{t.mastery}%</td>
                    <td className="py-2">{t.next_review || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

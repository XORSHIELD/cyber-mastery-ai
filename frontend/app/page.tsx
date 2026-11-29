"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import ProgressCharts, { type CategoryDatum } from "@/components/ProgressCharts";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  getDaily,
  getOverview,
  getTopics,
  type DailyPack,
  type Overview,
  type Topic,
} from "@/lib/api";

function Card({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <h2 className="mb-3 text-base font-semibold">{title}</h2>
      {children}
    </section>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <p className="font-mono text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">{label}</p>
      <p className="mt-1 text-2xl font-bold tabular-nums">{value}</p>
    </div>
  );
}

export default function DashboardPage() {
  const { token, user } = useAuth();
  const [topics, setTopics] = useState<Topic[] | null>(null);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [daily, setDaily] = useState<DailyPack | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const t = await getTopics();
      setTopics(t);
      if (token) {
        const [o, d] = await Promise.all([
          getOverview(token),
          getDaily(token),
        ]);
        setOverview(o);
        setDaily(d);
      } else {
        setOverview(null);
        setDaily(null);
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    void load();
  }, [load]);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading dashboard…</p>;
  }

  if (error || !topics) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Backend unreachable</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          {error ?? "Could not load topics."}
        </p>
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

  const chartData: CategoryDatum[] = overview
    ? Object.entries(overview.by_category).map(([category, v]) => ({
        category,
        mastery: v.mastery,
        topics: v.topics,
      }))
    : Object.entries(
        topics.reduce<Record<string, { q: number; t: number }>>((acc, t) => {
          const c = acc[t.category] ?? { q: 0, t: 0 };
          c.q += t.question_count;
          c.t += 1;
          acc[t.category] = c;
          return acc;
        }, {}),
      ).map(([category, v]) => ({
        category,
        mastery: v.q,
        topics: v.t,
      }));

  const inProgress =
    overview?.topics.filter((t) => t.seen > 0).sort((a, b) => b.seen - a.seen) ?? [];
  const recommended = overview?.recommendations[0];
  const completedCount =
    overview?.topics.filter((t) => t.mastery >= 80).length ?? 0;
  const todayStr = new Date().toISOString().slice(0, 10);
  const soonStr = new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10);
  const revisions = (overview?.topics ?? [])
    .filter((t) => t.next_review && t.next_review <= soonStr)
    .sort((a, b) => (a.next_review < b.next_review ? -1 : 1))
    .slice(0, 6);
  const revisionLabel = (d: string) =>
    d < todayStr ? "Overdue" : d === todayStr ? "Today" : d;

  return (
    <div className="flex flex-col gap-6">
      <div className="bg-blueprint -mx-4 rounded-xl px-4 py-6">
        {!user && (
          <p className="font-mono text-xs font-semibold uppercase tracking-widest text-cyan-700 dark:text-cyan-400">
            Learn · Practise · Master · Defend
          </p>
        )}
        <h1 className="mt-1 text-3xl font-extrabold tracking-tight">
          {user ? `Welcome back, ${user.display_name}` : "Cyber Mastery Dashboard"}
        </h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {topics.length} topics across{" "}
          {new Set(topics.map((t) => t.category)).size} categories.{" "}
          {user && overview ? (
            <>
              Learning level: {user.level} · {completedCount} completed ·{" "}
              {inProgress.length} in progress.
            </>
          ) : (
            !user && (
              <>
                <Link href="/login" className="font-medium text-cyan-700 underline dark:text-cyan-400">
                  Sign in
                </Link>{" "}
                to track mastery, streaks and weak areas.
              </>
            )
          )}
        </p>
      </div>

      {overview && overview.totals.attempts === 0 && (
        <div className="rounded-lg border border-cyan-700/40 bg-cyan-50 p-5 dark:border-cyan-500/40 dark:bg-slate-800">
          <h2 className="text-lg font-bold">New here? Start with a placement check.</h2>
          <p className="mt-1 text-sm text-slate-700 dark:text-slate-300">
            8 quick questions, 2 minutes — then your dashboard builds a
            personalised learning path from your answers.
          </p>
          <Link
            href="/quiz?placement=1"
            className="mt-3 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
          >
            Start placement check
          </Link>
        </div>
      )}

      {overview && (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <Stat label="Mastery score" value={`${overview.mastery_avg}%`} />
          <Stat label="Rank" value={`Lv ${overview.user.xp_level} ${overview.user.xp_title}`} />
          <Stat label="Day streak" value={String(overview.user.streak_count)} />
          <Stat label="Total XP" value={String(overview.user.xp)} />
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <Card
            title={overview ? "Mastery by category" : "Questions by category"}
          >
            <ProgressCharts data={chartData} />
          </Card>
        </div>
        <Card title="Recommended next">
          {recommended ? (
            <>
              <p className="text-sm text-slate-700 dark:text-slate-300">
                {recommended}
              </p>
              <Link
                href="/topics"
                className="mt-3 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
              >
                Open topics
              </Link>
            </>
          ) : (
            <>
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Start with the foundations path — sign in to get personalised
                recommendations.
              </p>
              <Link
                href="/topics"
                className="mt-3 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
              >
                Browse topics
              </Link>
            </>
          )}
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card title="Daily challenge">
          {daily ? (
            <>
              <p className="text-sm text-slate-700 dark:text-slate-300">
                {daily.day} — {daily.questions.length} questions across{" "}
                {daily.sections.length} sections.{" "}
                {daily.completed ? "Completed. Well done." : "Not completed yet."}
              </p>
              <ul className="mt-2 list-inside list-disc text-sm text-slate-600 dark:text-slate-400">
                {daily.sections.map((s) => (
                  <li key={s.key}>
                    {s.label} ({s.question_ids.length})
                  </li>
                ))}
              </ul>
              <Link
                href="/daily"
                className="mt-3 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
              >
                {daily.completed ? "Review today's challenge" : "Start today's challenge"}
              </Link>
            </>
          ) : (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              A fresh 8-question set every day — quick-fire, technical,
              scenario and revision.{" "}
              <Link href="/login" className="font-medium text-cyan-700 underline dark:text-cyan-400">
                Sign in
              </Link>{" "}
              to see today&apos;s challenge.
            </p>
          )}
        </Card>
        <Card title="Topics in progress">
          {inProgress.length === 0 ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Nothing started yet.{" "}
              <Link href="/topics" className="font-medium text-cyan-700 underline dark:text-cyan-400">
                Pick a topic
              </Link>{" "}
              to begin.
            </p>
          ) : (
            <ul className="flex flex-col gap-2 text-sm">
              {inProgress.slice(0, 6).map((t) => (
                <li key={t.slug} className="flex items-center justify-between gap-2">
                  <Link
                    href={`/topics/${t.slug}`}
                    className="font-medium text-cyan-700 underline dark:text-cyan-400"
                  >
                    {t.title}
                  </Link>
                  <span className="text-slate-500 dark:text-slate-400">
                    {t.mastery}% · {t.seen} seen
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>
        <Card title="Recent results">
          {!overview || overview.recent_attempts.length === 0 ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              No attempts yet — results land here after your first practice
              set.
            </p>
          ) : (
            <ul className="flex flex-col gap-2 text-sm">
              {overview.recent_attempts.slice(0, 6).map((a) => (
                <li key={a.id} className="flex items-center justify-between gap-2">
                  <span className="text-slate-700 dark:text-slate-300">
                    {a.title || a.mode} · {a.num_questions}Q
                  </span>
                  <span className="font-semibold">
                    {a.score_pct.toFixed(0)}%{a.band ? ` · ${a.band}` : ""}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      {overview && (
        <div className="grid gap-6 lg:grid-cols-3">
          <Card title="Upcoming revisions">
            {revisions.length === 0 ? (
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Nothing due — new reviews appear as you practise.
              </p>
            ) : (
              <ul className="flex flex-col gap-2 text-sm">
                {revisions.map((t) => (
                  <li key={t.slug} className="flex items-center justify-between gap-2">
                    <Link
                      href={`/quiz?topic=${t.slug}`}
                      className="font-medium text-cyan-700 underline dark:text-cyan-400"
                    >
                      {t.title}
                    </Link>
                    <span
                      className={
                        t.next_review < todayStr
                          ? "font-semibold text-red-600"
                          : "text-slate-500 dark:text-slate-400"
                      }
                    >
                      {revisionLabel(t.next_review)}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </Card>
          <Card title="Needs work">
            {overview.weak.length === 0 ? (
              <p className="text-sm text-slate-600 dark:text-slate-400">
                No weak areas flagged — keep practising to sharpen the signal.
              </p>
            ) : (
              <ul className="flex flex-col gap-2 text-sm">
                {overview.weak.map((w) => (
                  <li key={w.slug} className="flex items-center justify-between gap-2">
                    <Link
                      href={`/topics/${w.slug}`}
                      className="font-medium text-cyan-700 underline dark:text-cyan-400"
                    >
                      {w.title}
                    </Link>
                    <span className="text-slate-500 dark:text-slate-400">
                      {(w.accuracy * 100).toFixed(0)}% accuracy
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </Card>
          <Card title="Strong areas">
            {overview.strong.length === 0 ? (
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Strengths appear after at least 3 questions per topic.
              </p>
            ) : (
              <ul className="flex flex-col gap-2 text-sm">
                {overview.strong.map((s) => (
                  <li key={s.slug} className="flex items-center justify-between gap-2">
                    <Link
                      href={`/topics/${s.slug}`}
                      className="font-medium text-cyan-700 underline dark:text-cyan-400"
                    >
                      {s.title}
                    </Link>
                    <span className="font-semibold text-teal-700 dark:text-teal-400">
                      {s.mastery}% mastery
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}

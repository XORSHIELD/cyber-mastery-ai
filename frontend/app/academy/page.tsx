"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  getAcademyCurriculum,
  getAcademyRank,
  getDaily,
  getLeaderboardMe,
  getOverview,
  type AcademyLevel,
  type AcademyRank,
  type DailyPack,
  type LeaderboardMe,
  type Overview,
} from "@/lib/api";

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

const btn =
  "mt-3 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800";

export default function AcademyPage() {
  const { token, user } = useAuth();
  const [levels, setLevels] = useState<AcademyLevel[] | null>(null);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [daily, setDaily] = useState<DailyPack | null>(null);
  const [rank, setRank] = useState<AcademyRank | null>(null);
  const [position, setPosition] = useState<LeaderboardMe | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const lv = await getAcademyCurriculum();
      setLevels(lv);
      if (token) {
        const [o, d, r, p] = await Promise.all([
          getOverview(token),
          getDaily(token),
          getAcademyRank(token),
          getLeaderboardMe(token, "global"),
        ]);
        setOverview(o);
        setDaily(d);
        setRank(r);
        setPosition(p);
      } else {
        setOverview(null);
        setDaily(null);
        setRank(null);
        setPosition(null);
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
    return <p className="text-slate-600 dark:text-slate-400">Loading academy…</p>;
  }

  if (error || !levels) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Backend unreachable</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          {error ?? "Could not load the academy."}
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

  const academySlugs = Array.from(
    new Set(levels.flatMap((l) => l.topics.map((t) => t.slug))),
  );
  const bySlug = new Map((overview?.topics ?? []).map((t) => [t.slug, t]));
  const academyProgress = academySlugs.filter((s) => (bySlug.get(s)?.mastery ?? 0) >= 80);
  const academyAvg = academySlugs.length
    ? Math.round(
        academySlugs.reduce((n, s) => n + (bySlug.get(s)?.mastery ?? 0), 0) /
          academySlugs.length,
      )
    : 0;
  const inProgress = academySlugs
    .map((s) => bySlug.get(s))
    .filter((t) => t && t.seen > 0)
    .sort((a, b) => (b?.seen ?? 0) - (a?.seen ?? 0));
  const nextUp =
    academySlugs.find((s) => (bySlug.get(s)?.mastery ?? 0) < 80) ?? academySlugs[0];
  const revisions = academySlugs
    .map((s) => bySlug.get(s))
    .filter((t) => t && t.next_review)
    .sort((a, b) => ((a?.next_review ?? "") < (b?.next_review ?? "") ? -1 : 1))
    .slice(0, 4);
  const accuracy =
    overview && overview.totals.questions > 0
      ? `${overview.totals.avg_pct.toFixed(0)}%`
      : "—";

  return (
    <div className="flex flex-col gap-6">
      <div className="bg-blueprint -mx-4 rounded-xl px-4 py-6">
        <p className="font-mono text-xs font-semibold uppercase tracking-widest text-violet-700 dark:text-violet-400">
          Port &amp; Protocol Mastery Academy
        </p>
        <h1 className="mt-1 text-3xl font-extrabold tracking-tight">
          {user ? `Welcome back, ${user.display_name}` : "Understand the Network. Master the Protocols."}
        </h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Think like a cybersecurity professional — {levels.length} levels,{" "}
          {academySlugs.length} topics, hands-on labs and exams.
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          <Link
            href={nextUp ? `/topics/${nextUp}` : "/topics"}
            className="rounded-md bg-violet-700 px-5 py-2.5 text-sm font-bold text-white hover:bg-violet-800"
          >
            Start learning
          </Link>
          <Link
            href="/academy/protocols"
            className="rounded-md border border-violet-700 px-5 py-2.5 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
          >
            Browse protocol library
          </Link>
          <Link
            href="/academy/leaderboard"
            className="rounded-md border border-slate-400 px-5 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-100 dark:border-slate-500 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            Leaderboard
          </Link>
        </div>
        {overview && (
          <div className="mt-4 max-w-md">
            <div className="flex justify-between text-xs font-semibold text-slate-600 dark:text-slate-400">
              <span>Academy progress</span>
              <span className="tabular-nums">{academyAvg}%</span>
            </div>
            <div
              className="mt-1 h-2.5 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700"
              role="progressbar"
              aria-valuenow={academyAvg}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="Academy progress"
            >
              <div
                className="h-full rounded-full bg-gradient-to-r from-cyan-600 to-violet-600"
                style={{ width: `${academyAvg}%` }}
              />
            </div>
          </div>
        )}
      </div>

      {overview && (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <Stat label="Academy rank" value={rank ? `${rank.title}` : "—"} />
          <Stat label="Total XP" value={String(overview.user.xp)} />
          <Stat label="Day streak" value={String(overview.user.streak_count)} />
          <Stat label="Questions answered" value={String(overview.totals.questions)} />
          <Stat label="Accuracy" value={accuracy} />
          <Stat label="Academy topics mastered" value={`${academyProgress.length}/${academySlugs.length}`} />
          <Stat label="Badges earned" value={String(overview.badges.length)} />
          <Stat
            label="Global rank"
            value={
              position?.rank !== null && position?.rank !== undefined
                ? `#${position.rank} of ${position.total}`
                : "—"
            }
          />
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <Card title="Continue learning">
          {inProgress.length === 0 ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              {user
                ? "Nothing started yet — your first level awaits."
                : "Sign in to track your path through the 6 levels."}{" "}
              <Link href="/topics/networking-fundamentals" className="font-medium text-cyan-700 underline dark:text-cyan-400">
                Begin Level 1
              </Link>
            </p>
          ) : (
            <ul className="flex flex-col gap-2 text-sm">
              {inProgress.slice(0, 5).map((t) => (
                <li key={t!.slug} className="flex items-center justify-between gap-2">
                  <Link
                    href={`/topics/${t!.slug}`}
                    className="font-medium text-cyan-700 underline dark:text-cyan-400"
                  >
                    {t!.title}
                  </Link>
                  <span className="text-slate-500 dark:text-slate-400">
                    {t!.mastery}% mastery
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>
        <Card title="Daily challenge">
          {daily ? (
            <>
              <p className="text-sm text-slate-700 dark:text-slate-300">
                {daily.day} — {daily.questions.length} questions.{" "}
                {daily.completed ? "Completed. Well done." : "Not completed yet."}
              </p>
              <Link href="/daily" className={btn}>
                {daily.completed ? "Review today's challenge" : "Start today's challenge"}
              </Link>
            </>
          ) : (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              A fresh set every day.{" "}
              <Link href="/login" className="font-medium text-cyan-700 underline dark:text-cyan-400">
                Sign in
              </Link>{" "}
              to take part.
            </p>
          )}
        </Card>
        <Card title="Quick revision">
          <div className="mb-3 flex flex-wrap gap-2">
            <Link
              href="/academy/flashcards"
              className="rounded-md bg-violet-700 px-3 py-1.5 text-sm font-semibold text-white hover:bg-violet-800"
            >
              Flashcards
            </Link>
            <Link
              href="/academy/memory"
              className="rounded-md border border-violet-700 px-3 py-1.5 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
            >
              60-second sprint
            </Link>
          </div>
          {revisions.length === 0 ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Nothing due — reviews appear as you practise.
            </p>
          ) : (
            <ul className="flex flex-col gap-2 text-sm">
              {revisions.map((t) => (
                <li key={t!.slug} className="flex items-center justify-between gap-2">
                  <Link
                    href={`/quiz?topic=${t!.slug}`}
                    className="font-medium text-cyan-700 underline dark:text-cyan-400"
                  >
                    {t!.title}
                  </Link>
                  <span className="text-slate-500 dark:text-slate-400">{t!.next_review}</span>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card title="Test your knowledge">
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Adaptive quizzes and timed exams across every academy topic.
          </p>
          <div className="flex flex-wrap gap-2">
            <Link href="/academy/exams" className={btn}>
              Level exams
            </Link>
            <Link href="/quiz" className={btn}>
              Practice &amp; exams
            </Link>
            <Link
              href="/academy/report"
              className="mt-3 inline-block rounded-md border border-violet-700 px-4 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
            >
              My academy report
            </Link>
            <Link
              href="/quiz?topic=network-ports-protocols&difficulty=4,5"
              className="mt-3 inline-block rounded-md border border-violet-700 px-4 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
            >
              Advanced ports quiz
            </Link>
          </div>
        </Card>
        <Card title="Practical labs">
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Guided networking labs: Nmap, Wireshark, DNS, TCP and full
            enumeration — investigate, decide, get debriefed.
          </p>
          <Link href="/academy/labs" className={btn}>
            Open labs
          </Link>
        </Card>
        <Card title="My achievements">
          {!overview || overview.badges.length === 0 ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              No badges yet — finish your first quiz to earn one.
            </p>
          ) : (
            <ul className="flex flex-wrap gap-2 text-sm">
              {overview.badges.map((b) => (
                <li
                  key={b.slug}
                  className="rounded-full border border-violet-700/40 bg-violet-50 px-3 py-1 font-medium text-violet-800 dark:bg-slate-800 dark:text-violet-300"
                >
                  {b.name}
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <Card title="Curriculum — 6 levels">
        <ol className="flex flex-col gap-4">
          {levels.map((l) => (
            <li key={l.level} className="rounded-lg border border-slate-200 p-3 dark:border-slate-700">
              <p className="font-semibold">
                <span className="mr-2 inline-block rounded-md bg-slate-900 px-2 py-0.5 font-mono text-xs text-white">
                  L{l.level}
                </span>
                {l.title}
              </p>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{l.description}</p>
              <ul className="mt-2 flex flex-wrap gap-2 text-sm">
                {l.topics.map((t) => {
                  const m = bySlug.get(t.slug)?.mastery;
                  return (
                    <li key={t.slug}>
                      <Link
                        href={`/topics/${t.slug}`}
                        className="inline-block rounded-full border border-slate-300 px-3 py-1 font-medium text-cyan-700 hover:bg-cyan-50 dark:border-slate-600 dark:text-cyan-400 dark:hover:bg-slate-800"
                      >
                        {t.title}
                        {m !== undefined && m > 0 && (
                          <span className="ml-1 text-xs text-slate-500">· {m}%</span>
                        )}
                      </Link>
                    </li>
                  );
                })}
              </ul>
            </li>
          ))}
        </ol>
      </Card>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  getLeaderboard,
  getLeaderboardMe,
  type Leaderboard,
  type LeaderboardMe,
} from "@/lib/api";

const SCOPES = [
  { key: "global", label: "Global" },
  { key: "weekly", label: "Weekly" },
  { key: "monthly", label: "Monthly" },
] as const;

type Scope = (typeof SCOPES)[number]["key"];

export default function LeaderboardPage() {
  const { token } = useAuth();
  const [scope, setScope] = useState<Scope>("global");
  const [board, setBoard] = useState<Leaderboard | null>(null);
  const [me, setMe] = useState<LeaderboardMe | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      const b = await getLeaderboard(scope);
      setBoard(b);
      if (token) {
        setMe(await getLeaderboardMe(token, scope));
      } else {
        setMe(null);
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not load the leaderboard.");
    }
  }, [scope, token]);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link
          href="/academy"
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          ← Academy
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">Leaderboard</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Server-side scores only — XP is earned from graded attempts, never
          submitted by clients.
        </p>
      </div>
      <div className="flex gap-2" role="tablist" aria-label="Leaderboard scope">
        {SCOPES.map((s) => (
          <button
            key={s.key}
            type="button"
            role="tab"
            aria-selected={scope === s.key}
            onClick={() => setScope(s.key)}
            className={
              scope === s.key
                ? "rounded-md bg-violet-700 px-4 py-1.5 text-sm font-semibold text-white"
                : "rounded-md border border-slate-300 px-4 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-800"
            }
          >
            {s.label}
          </button>
        ))}
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {!board ? (
        <p className="text-slate-600 dark:text-slate-400">Loading…</p>
      ) : board.entries.length === 0 ? (
        <p className="text-sm text-slate-600 dark:text-slate-400">
          No scores yet for this period — be the first.
        </p>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-900">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase tracking-wider text-slate-500 dark:border-slate-700 dark:text-slate-400">
                <th className="px-4 py-2">Rank</th>
                <th className="px-4 py-2">Student</th>
                <th className="px-4 py-2 text-right">XP</th>
                <th className="px-4 py-2 text-right">Accuracy</th>
                <th className="px-4 py-2">Level</th>
              </tr>
            </thead>
            <tbody>
              {board.entries.map((e) => {
                const mine = me?.rank === e.rank;
                return (
                  <tr
                    key={e.rank}
                    className={
                      mine
                        ? "bg-violet-50 font-semibold dark:bg-slate-800"
                        : "odd:bg-slate-50 dark:odd:bg-slate-800/40"
                    }
                  >
                    <td className="px-4 py-2 font-mono tabular-nums">#{e.rank}</td>
                    <td className="px-4 py-2">
                      {e.display_name}
                      {mine && (
                        <span className="ml-2 rounded-full bg-violet-700 px-2 py-0.5 text-xs text-white">
                          you
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-2 text-right font-mono tabular-nums">{e.xp}</td>
                    <td className="px-4 py-2 text-right tabular-nums">
                      {e.accuracy.toFixed(0)}%
                    </td>
                    <td className="px-4 py-2">{e.level}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      {me && me.rank !== null && (
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Your position: <strong>#{me.rank}</strong> of {me.total} this {scope} period.
        </p>
      )}
    </div>
  );
}

"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  getFlashcards,
  getSchedule,
  reviewFlashcard,
  type Flashcard,
  type FlashSchedule,
} from "@/lib/api";

type Result = "know" | "practice" | "dontknow";

const RESULT_LABEL: Record<Result, string> = {
  know: "I know this",
  practice: "Need more practice",
  dontknow: "I don't know this",
};

const BOX_LABEL = ["Unseen", "1-day box", "3-day box", "7-day box", "14-day box", "30-day box"];

export default function FlashcardsPage() {
  const { token } = useAuth();
  const [deck, setDeck] = useState<Flashcard[] | null>(null);
  const [schedule, setSchedule] = useState<FlashSchedule | null>(null);
  const [index, setIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [reviewing, setReviewing] = useState(false);
  const [xp, setXp] = useState(0);
  const [done, setDone] = useState(0);

  const load = useCallback(async () => {
    if (!token) {
      setDeck(null);
      return;
    }
    setError(null);
    try {
      const [cards, sched] = await Promise.all([
        getFlashcards(token, 20),
        getSchedule(token),
      ]);
      setDeck(cards);
      setSchedule(sched);
      setIndex(0);
      setFlipped(false);
      setDone(0);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not load flashcards.");
    }
  }, [token]);

  useEffect(() => {
    void load();
  }, [load]);

  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Flashcards need a sign-in</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Reviews drive your spaced-repetition schedule.{" "}
          <Link href="/login" className="font-medium text-cyan-700 underline dark:text-cyan-400">
            Sign in
          </Link>{" "}
          to start.
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load flashcards</h1>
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

  if (!deck) {
    return <p className="text-slate-600 dark:text-slate-400">Loading your deck…</p>;
  }

  if (deck.length === 0) {
    return <p className="text-slate-600 dark:text-slate-400">No cards due — the library is fully reviewed.</p>;
  }

  if (index >= deck.length) {
    return (
      <div className="flex flex-col gap-4">
        <Link href="/academy" className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400">
          ← Academy
        </Link>
        <div className="rounded-lg border border-slate-200 bg-white p-6 text-center dark:border-slate-700 dark:bg-slate-900">
          <h1 className="text-2xl font-bold">Deck complete</h1>
          <p className="mt-2 text-slate-600 dark:text-slate-400">
            Reviewed {done} cards · earned {xp} XP. Overdue cards return on their 1/3/7/14/30-day schedule.
          </p>
          <div className="mt-4 flex flex-wrap justify-center gap-2">
            <button
              type="button"
              onClick={() => void load()}
              className="rounded-md bg-violet-700 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-800"
            >
              Load next deck
            </button>
            <Link
              href="/academy/memory"
              className="rounded-md border border-violet-700 px-4 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
            >
              Try the 60-second challenge
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const card = deck[index];

  const review = async (result: Result) => {
    if (!token || reviewing) return;
    setReviewing(true);
    try {
      const out = await reviewFlashcard(token, { port: card.port, result });
      setXp((n) => n + out.xp_earned);
      setDone((n) => n + 1);
      setIndex((i) => i + 1);
      setFlipped(false);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not save your review.");
    } finally {
      setReviewing(false);
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link href="/academy" className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400">
          ← Academy
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">Flashcards</h1>
        {schedule && (
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            {schedule.due} due · {schedule.reviewed}/{schedule.total} protocols in rotation · boxes{" "}
            {[1, 2, 3, 4, 5].map((b) => `B${b}:${schedule.boxes[String(b)] ?? 0}`).join(" ")}
          </p>
        )}
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Card {index + 1} of {deck.length} · {BOX_LABEL[card.box] ?? `Box ${card.box}`}
          {card.next_review ? ` · was due ${card.next_review}` : " · new card"} · {xp} XP earned
        </p>
        <div
          className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700"
          role="progressbar"
          aria-valuenow={index}
          aria-valuemin={0}
          aria-valuemax={deck.length}
          aria-label="Deck progress"
        >
          <div
            className="h-full rounded-full bg-gradient-to-r from-cyan-600 to-violet-600"
            style={{ width: `${(index / deck.length) * 100}%` }}
          />
        </div>
      </div>

      <button
        type="button"
        onClick={() => setFlipped((f) => !f)}
        aria-label={flipped ? "Hide answer" : "Reveal answer"}
        className="mx-auto flex min-h-56 w-full max-w-md flex-col items-center justify-center gap-2 rounded-xl border-2 border-violet-700/40 bg-white p-8 text-center shadow-sm hover:border-violet-700 dark:bg-slate-900"
      >
        {!flipped ? (
          <>
            <span className="font-mono text-xs font-semibold uppercase tracking-widest text-slate-500 dark:text-slate-400">
              Port
            </span>
            <span className="font-mono text-6xl font-extrabold tabular-nums">{card.port}</span>
            <span className="mt-2 text-sm text-slate-500 dark:text-slate-400">Tap to reveal — recall first.</span>
          </>
        ) : (
          <>
            <span className="font-mono text-xs font-semibold uppercase tracking-widest text-slate-500 dark:text-slate-400">
              {card.port} · {card.category}
            </span>
            <span className="text-3xl font-extrabold">
              {card.service} — {card.full_name}
            </span>
            <Link
              href={`/academy/protocols/${card.port}`}
              onClick={(e) => e.stopPropagation()}
              className="mt-2 text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
            >
              Open the full protocol entry
            </Link>
          </>
        )}
      </button>

      <div className="mx-auto flex w-full max-w-md flex-col gap-2">
        {(Object.keys(RESULT_LABEL) as Result[]).map((r) => (
          <button
            key={r}
            type="button"
            disabled={reviewing || !flipped}
            onClick={() => void review(r)}
            className={
              r === "know"
                ? "rounded-md bg-teal-700 px-4 py-2.5 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-40"
                : r === "practice"
                  ? "rounded-md bg-amber-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-amber-700 disabled:opacity-40"
                  : "rounded-md border border-red-700 px-4 py-2.5 text-sm font-semibold text-red-700 hover:bg-red-50 disabled:opacity-40 dark:text-red-400 dark:hover:bg-slate-800"
            }
          >
            {RESULT_LABEL[r]}
          </button>
        ))}
        {!flipped && (
          <p className="text-center text-xs text-slate-500 dark:text-slate-400">
            Reveal the card before grading yourself — honest recall builds retention.
          </p>
        )}
      </div>
    </div>
  );
}

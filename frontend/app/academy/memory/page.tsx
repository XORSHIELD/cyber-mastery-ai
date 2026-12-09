"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import AnswerInput from "@/components/AnswerInput";
import ReportSummary from "@/components/ReportSummary";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  generateQuestions,
  submitAttempt,
  type AttemptReport,
  type QuizQuestion,
} from "@/lib/api";

const SECONDS = 60;
const COUNT = 15;

type Phase = "intro" | "run" | "report";

export default function MemoryChallengePage() {
  const { token } = useAuth();
  const [phase, setPhase] = useState<Phase>("intro");
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [left, setLeft] = useState(SECONDS);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<AttemptReport | null>(null);
  const startRef = useRef(0);
  const doneRef = useRef(false);
  const answersRef = useRef(answers);
  answersRef.current = answers;

  const submit = async () => {
    if (!token || doneRef.current) return;
    doneRef.current = true;
    setBusy(true);
    try {
      const payload = questions.map((q) => ({
        question_id: q.id,
        response: answersRef.current[q.id] ?? "",
      }));
      const r = await submitAttempt(token, {
        mode: "memory",
        title: "60-second port sprint",
        topic_slug: "network-ports-protocols",
        answers: payload,
        duration_seconds: SECONDS - left,
        meta: { challenge: "port-sprint-60" },
      });
      setReport(r);
      setPhase("report");
    } catch (e) {
      doneRef.current = false;
      setError(e instanceof ApiError ? e.message : "Could not submit the challenge.");
    } finally {
      setBusy(false);
    }
  };
  const submitRef = useRef(submit);
  submitRef.current = submit;

  useEffect(() => {
    if (phase !== "run") return;
    const t = setInterval(() => {
      setLeft((s) => {
        if (s <= 1) {
          clearInterval(t);
          void submitRef.current();
          return 0;
        }
        return s - 1;
      });
    }, 1000);
    return () => clearInterval(t);
  }, [phase]);

  const start = async () => {
    if (!token) return;
    setBusy(true);
    setError(null);
    try {
      const qs = await generateQuestions(token, {
        topic_slug: "network-ports-protocols",
        qtypes: ["mcq", "tf", "fill"],
        count: COUNT,
        include_revision: false,
      });
      if (qs.length === 0) {
        setError("No port questions available right now.");
        return;
      }
      doneRef.current = false;
      startRef.current = Date.now();
      setQuestions(qs);
      setAnswers({});
      setLeft(SECONDS);
      setReport(null);
      setPhase("run");
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not start the challenge.");
    } finally {
      setBusy(false);
    }
  };

  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Memory challenge needs a sign-in</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Scores are graded server-side and feed your XP and leaderboard position.{" "}
          <Link href="/login" className="font-medium text-cyan-700 underline dark:text-cyan-400">
            Sign in
          </Link>{" "}
          to play.
        </p>
      </div>
    );
  }

  if (phase === "report" && report) {
    return (
      <div className="flex flex-col gap-4">
        <Link href="/academy" className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400">
          ← Academy
        </Link>
        <h1 className="text-2xl font-bold tracking-tight">Sprint result</h1>
        <ReportSummary
          report={report}
          actions={
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => {
                  setPhase("intro");
                  setReport(null);
                }}
                className="rounded-md bg-violet-700 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-800"
              >
                Run it again
              </button>
              <Link
                href="/academy/flashcards"
                className="rounded-md border border-violet-700 px-4 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
              >
                Review flashcards
              </Link>
            </div>
          }
        />
      </div>
    );
  }

  if (phase === "run") {
    const answered = questions.filter((q) => (answers[q.id] ?? "").trim() !== "").length;
    return (
      <div className="flex flex-col gap-4">
        <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-white p-3 text-sm dark:border-slate-700 dark:bg-slate-900">
          <span className="font-semibold">60-second port sprint</span>
          <span
            className={`font-mono text-xl font-bold tabular-nums ${left <= 10 ? "text-red-600" : "text-violet-700 dark:text-violet-400"}`}
            role="timer"
            aria-label={`${left} seconds left`}
          >
            0:{left.toString().padStart(2, "0")}
          </span>
          <div
            className="h-2 min-w-24 flex-1 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700"
            role="progressbar"
            aria-valuenow={left}
            aria-valuemin={0}
            aria-valuemax={SECONDS}
            aria-label="Time left"
          >
            <div
              className="h-full rounded-full bg-gradient-to-r from-violet-600 to-cyan-600"
              style={{ width: `${(left / SECONDS) * 100}%` }}
            />
          </div>
          <span className="text-slate-500 dark:text-slate-400">
            {answered}/{questions.length} answered
          </span>
        </div>
        {error && <p className="text-sm text-red-600">{error}</p>}
        {questions.map((q, i) => (
          <div
            key={q.id}
            className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
          >
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Q{i + 1} · level {q.difficulty}
            </p>
            <p className="mt-1 text-[15px] font-medium">{q.prompt}</p>
            <AnswerInput q={q} value={answers[q.id] ?? ""} onChange={(v) => setAnswers((a) => ({ ...a, [q.id]: v }))} />
          </div>
        ))}
        <button
          type="button"
          onClick={() => void submitRef.current()}
          disabled={busy}
          className="rounded-md bg-violet-700 px-4 py-2.5 text-sm font-bold text-white hover:bg-violet-800 disabled:opacity-50"
        >
          {busy ? "Submitting…" : "Finish early"}
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link href="/academy" className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400">
          ← Academy
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">60-second port sprint</h1>
        <p className="mt-1 max-w-2xl text-slate-600 dark:text-slate-400">
          {COUNT} port questions, one minute, no pauses. Answer from memory — the timer auto-submits, the
          server grades every answer, and XP counts toward your rank and leaderboard position.
        </p>
      </div>
      <div className="max-w-2xl rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
        <ul className="list-inside list-disc text-sm text-slate-700 dark:text-slate-300">
          <li>Ports, services, transports and quick security calls.</li>
          <li>Blank answers score zero — a fast guess beats a blank.</li>
          <li>Every run draws fresh questions; repeats come from your weak areas.</li>
        </ul>
        {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
        <button
          type="button"
          onClick={() => void start()}
          disabled={busy}
          className="mt-4 rounded-md bg-violet-700 px-5 py-2.5 text-sm font-bold text-white hover:bg-violet-800 disabled:opacity-50"
        >
          {busy ? "Drawing questions…" : "Start the sprint"}
        </button>
      </div>
    </div>
  );
}

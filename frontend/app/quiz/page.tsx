"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import AnswerInput from "@/components/AnswerInput";
import MicButton from "@/components/MicButton";
import ReportSummary from "@/components/ReportSummary";
import SpeakButton from "@/components/SpeakButton";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  generateQuestions,
  getTopics,
  getTracks,
  saveTranscript,
  submitAttempt,
  type AttemptReport,
  type QuizQuestion,
  type Topic,
  type Track,
} from "@/lib/api";

type Phase = "setup" | "run" | "report";
type Source = "mixed" | "topic" | "track";

const COUNTS = [5, 10, 15, 20, 30, 50];
const EXAM_SECONDS_PER_QUESTION = 90;

function formatTime(total: number): string {
  const m = Math.floor(total / 60);
  const s = total % 60;
  return `${m}:${s.toString().padStart(2, "0")}`;
}

function SetupForm({
  token,
  initialTopic,
  initialTrack,
  initialMode,
  initialDifficulty,
  onStart,
}: {
  token: string;
  initialTopic: string | null;
  initialTrack: string | null;
  initialMode: string | null;
  initialDifficulty: number[] | null;
  onStart: (qs: QuizQuestion[], opts: { mode: string; seconds: number; title: string }) => void;
}) {
  const [topics, setTopics] = useState<Topic[] | null>(null);
  const [tracks, setTracks] = useState<Track[] | null>(null);
  const [source, setSource] = useState<Source>(
    initialTrack ? "track" : initialTopic ? "topic" : "mixed",
  );
  const [topic, setTopic] = useState(initialTopic ?? "");
  const [track, setTrack] = useState(initialTrack ?? "");
  const [count, setCount] = useState(10);
  const [levels, setLevels] = useState<number[]>(
    initialDifficulty && initialDifficulty.length > 0 ? initialDifficulty : [1, 2, 3, 4, 5],
  );
  const [mode, setMode] = useState(initialMode === "exam" ? "exam" : "practice");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([getTopics(), getTracks()])
      .then(([t, r]) => {
        setTopics(t);
        setTracks(r);
        if (!initialTopic) setTopic(t[0]?.slug ?? "");
        if (r[0]) setTrack((s) => s || r[0].slug);
      })
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load topics."),
      );
  }, [initialTopic]);

  const toggleLevel = (d: number) =>
    setLevels((ls) => (ls.includes(d) ? ls.filter((x) => x !== d) : [...ls, d].sort()));

  const start = async () => {
    if (busy || levels.length === 0) return;
    if (source === "topic" && !topic) return;
    if (source === "track" && !track) return;
    setBusy(true);
    setError(null);
    try {
      const qs = await generateQuestions(token, {
        topic_slug: source === "topic" ? topic : null,
        track_slug: source === "track" ? track : null,
        difficulty: levels.length === 5 ? null : levels,
        count,
        include_revision: true,
      });
      if (qs.length === 0) {
        setError("No questions match those filters — try a wider selection.");
        return;
      }
      const title =
        source === "topic" ? topic : source === "track" ? `track: ${track}` : "mixed set";
      onStart(qs, {
        mode,
        seconds: mode === "exam" ? qs.length * EXAM_SECONDS_PER_QUESTION : 0,
        title,
      });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not generate questions.");
    } finally {
      setBusy(false);
    }
  };

  if (!topics || !tracks) {
    return <p className="text-slate-600 dark:text-slate-400">{error ?? "Loading…"}</p>;
  }

  const selectCls =
    "w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-900";

  const applyPortsAdvanced = () => {
    setSource("topic");
    setTopic("network-ports-protocols");
    setLevels([4, 5]);
    setCount(10);
  };

  return (
    <div className="flex max-w-2xl flex-col gap-4 rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
      <div className="rounded-md border border-cyan-700/30 bg-cyan-50 p-3 text-sm dark:bg-slate-800">
        <p className="font-semibold">Advanced presets</p>
        <button
          type="button"
          onClick={applyPortsAdvanced}
          className="mt-2 rounded-md border border-cyan-700 px-3 py-1.5 text-sm font-semibold text-cyan-700 hover:bg-cyan-100 dark:text-cyan-400 dark:hover:bg-slate-700"
        >
          Advanced Ports &amp; Protocols (levels 4–5)
        </button>
      </div>
      <div>
        <p className="text-sm font-semibold">Question source</p>
        <div className="mt-1 flex gap-4 text-sm">
          {(["mixed", "topic", "track"] as Source[]).map((s) => (
            <label key={s} className="flex cursor-pointer items-center gap-1.5">
              <input
                type="radio"
                name="source"
                checked={source === s}
                onChange={() => setSource(s)}
                className="accent-cyan-700"
              />
              {s === "mixed" ? "Mixed (adaptive)" : s === "topic" ? "Topic" : "Track"}
            </label>
          ))}
        </div>
      </div>
      {source === "topic" && (
        <label className="block text-sm">
          <span className="font-semibold">Topic</span>
          <select value={topic} onChange={(e) => setTopic(e.target.value)} className={`mt-1 ${selectCls}`}>
            {topics.map((t) => (
              <option key={t.slug} value={t.slug}>
                {t.title} ({t.question_count})
              </option>
            ))}
          </select>
        </label>
      )}
      {source === "track" && (
        <div className="block text-sm">
          <label>
            <span className="font-semibold">Certification track</span>
            <select value={track} onChange={(e) => setTrack(e.target.value)} className={`mt-1 ${selectCls}`}>
              {tracks.map((t) => (
                <option key={t.slug} value={t.slug}>
                  {t.name}
                </option>
              ))}
            </select>
          </label>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Original XORSHIELD practice mapped to certification domains — not
            official exam content.
          </p>
        </div>
      )}
      <div className="flex gap-4">
        <label className="block flex-1 text-sm">
          <span className="font-semibold">Questions</span>
          <select value={count} onChange={(e) => setCount(Number(e.target.value))} className={`mt-1 ${selectCls}`}>
            {COUNTS.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>
        <div className="flex-1 text-sm">
          <p className="font-semibold">Difficulty</p>
          <div className="mt-2 flex gap-2">
            {[1, 2, 3, 4, 5].map((d) => (
              <label key={d} className="flex cursor-pointer items-center gap-1">
                <input
                  type="checkbox"
                  checked={levels.includes(d)}
                  onChange={() => toggleLevel(d)}
                  className="accent-cyan-700"
                />
                {d}
              </label>
            ))}
          </div>
        </div>
      </div>
      <div>
        <p className="text-sm font-semibold">Mode</p>
        <div className="mt-1 flex gap-4 text-sm">
          <label className="flex cursor-pointer items-center gap-1.5">
            <input
              type="radio"
              name="mode"
              checked={mode === "practice"}
              onChange={() => setMode("practice")}
              className="accent-cyan-700"
            />
            Practice (untimed)
          </label>
          <label className="flex cursor-pointer items-center gap-1.5">
            <input
              type="radio"
              name="mode"
              checked={mode === "exam"}
              onChange={() => setMode("exam")}
              className="accent-cyan-700"
            />
            Exam (timed, {formatTime(count * EXAM_SECONDS_PER_QUESTION)})
          </label>
        </div>
      </div>
      <p className="text-sm text-slate-500 dark:text-slate-400">
        AI-selected from your level, weak areas, and history — mastered
        questions only return once everything else is covered.
      </p>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <button
        type="button"
        onClick={() => void start()}
        disabled={busy || levels.length === 0}
        className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
      >
        {busy ? "Generating…" : "Start"}
      </button>
    </div>
  );
}

function QuizRunner({
  token,
  questions,
  opts,
  onDone,
}: {
  token: string;
  questions: QuizQuestion[];
  opts: { mode: string; seconds: number; title: string };
  onDone: (r: AttemptReport) => void;
}) {
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [left, setLeft] = useState(opts.seconds);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const startRef = useRef(Date.now());
  const doneRef = useRef(false);
  const answersRef = useRef(answers);
  answersRef.current = answers;
  const spokenRef = useRef<Set<number>>(new Set());

  const submit = async () => {
    if (doneRef.current || busy) return;
    doneRef.current = true;
    setBusy(true);
    setError(null);
    try {
      const payload = questions.map((q) => ({
        question_id: q.id,
        response: answersRef.current[q.id] ?? "",
      }));
      const report = await submitAttempt(token, {
        mode: opts.mode,
        title: opts.title,
        answers: payload,
        duration_seconds: Math.round((Date.now() - startRef.current) / 1000),
      });
      for (const item of payload) {
        if (spokenRef.current.has(item.question_id) && item.response.trim()) {
          saveTranscript(token, {
            kind: "answer",
            text: item.response.trim(),
            attempt_id: report.attempt_id,
          }).catch(() => {});
        }
      }
      onDone(report);
    } catch (e) {
      doneRef.current = false;
      setError(e instanceof ApiError ? e.message : "Could not submit answers.");
    } finally {
      setBusy(false);
    }
  };
  const submitRef = useRef(submit);
  submitRef.current = submit;

  useEffect(() => {
    if (opts.mode !== "exam") return;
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
  }, [opts.mode]);

  const answered = questions.filter((q) => (answers[q.id] ?? "").trim() !== "").length;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-white p-3 text-sm dark:border-slate-700 dark:bg-slate-900">
        <span className="font-semibold">
          {opts.mode === "exam" ? "Timed exam" : "Practice set"} — {opts.title}
        </span>
        {opts.mode === "exam" && (
          <span className={`font-mono font-bold ${left < 60 ? "text-red-600" : "text-cyan-700 dark:text-cyan-400"}`}>
            {formatTime(left)}
          </span>
        )}
        <span className="ml-auto text-slate-500 dark:text-slate-400">
          {answered}/{questions.length} answered
        </span>
      </div>
      {questions.map((q, i) => (
        <div
          key={q.id}
          className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
        >
          <div className="flex items-start justify-between gap-2">
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Q{i + 1} · {q.topic_slug} · level {q.difficulty}
            </p>
            <SpeakButton text={q.prompt} />
          </div>
          <p className="mt-1 text-[15px] font-medium">{q.prompt}</p>
          <AnswerInput
            q={q}
            value={answers[q.id] ?? ""}
            onChange={(v) => setAnswers((a) => ({ ...a, [q.id]: v }))}
            mic={
              <MicButton
                onText={(t) => {
                  spokenRef.current.add(q.id);
                  setAnswers((a) => ({ ...a, [q.id]: t }));
                }}
                onError={setError}
              />
            }
          />
        </div>
      ))}
      {error && <p className="text-sm text-red-600">{error}</p>}
      <button
        type="button"
        onClick={() => void submitRef.current()}
        disabled={busy}
        className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
      >
        {busy ? "Marking…" : "Submit answers"}
      </button>
    </div>
  );
}

function ReportView({ report, onRetry }: { report: AttemptReport; onRetry: () => void }) {
  return (
    <ReportSummary
      report={report}
      actions={
        <button
          type="button"
          onClick={onRetry}
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          New set
        </button>
      }
    />
  );
}

function PlacementStart({
  token,
  onStart,
}: {
  token: string;
  onStart: (qs: QuizQuestion[], o: { mode: string; seconds: number; title: string }) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const start = async () => {
    setBusy(true);
    setError(null);
    try {
      const qs = await generateQuestions(token, { count: 8, include_revision: true });
      onStart(qs, { mode: "practice", seconds: 0, title: "placement check" });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not start the check.");
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="max-w-2xl rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
      <h2 className="text-lg font-bold">Placement check</h2>
      <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
        8 quick questions across the foundations. Takes about 2 minutes, and
        your dashboard builds a personalised path from the result.
      </p>
      {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
      <button
        type="button"
        onClick={() => void start()}
        disabled={busy}
        className="mt-3 rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
      >
        {busy ? "Preparing…" : "Start placement check"}
      </button>
    </div>
  );
}

function QuizPageInner() {
  const params = useSearchParams();
  const topic = params.get("topic");
  const track = params.get("track");
  const modeParam = params.get("mode");
  const difficultyParam = params.get("difficulty");
  const initialDifficulty = difficultyParam
    ? difficultyParam
        .split(",")
        .map((s) => Number(s.trim()))
        .filter((n) => Number.isInteger(n) && n >= 1 && n <= 5)
    : null;
  const placement = params.get("placement") === "1";
  const { token, loading } = useAuth();
  const [phase, setPhase] = useState<Phase>("setup");
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [opts, setOpts] = useState({ mode: "practice", seconds: 0, title: "" });
  const [report, setReport] = useState<AttemptReport | null>(null);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Quiz & exams</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to practise questions and sit timed exams.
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

  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Quiz & exams</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Adaptive sets drawn from your progress and past mistakes.
        </p>
      </div>
      {phase === "setup" &&
        (placement ? (
          <PlacementStart
            token={token}
            onStart={(qs, o) => {
              setQuestions(qs);
              setOpts(o);
              setPhase("run");
            }}
          />
        ) : (
          <SetupForm
            token={token}
            initialTopic={topic}
            initialTrack={track}
            initialMode={modeParam}
            initialDifficulty={initialDifficulty}
            onStart={(qs, o) => {
              setQuestions(qs);
              setOpts(o);
              setPhase("run");
            }}
          />
        ))}
      {phase === "run" && (
        <QuizRunner
          token={token}
          questions={questions}
          opts={opts}
          onDone={(r) => {
            setReport(r);
            setPhase("report");
          }}
        />
      )}
      {phase === "report" && report && (
        <>
          <ReportView report={report} onRetry={() => setPhase("setup")} />
          <Link
            href="/"
            className="font-medium text-cyan-700 underline dark:text-cyan-400"
          >
            {placement
              ? "See your recommended learning path →"
              : "Back to dashboard →"}
          </Link>
        </>
      )}
    </div>
  );
}

export default function QuizPage() {
  return (
    <Suspense fallback={<p className="text-slate-600 dark:text-slate-400">Loading quiz…</p>}>
      <QuizPageInner />
    </Suspense>
  );
}

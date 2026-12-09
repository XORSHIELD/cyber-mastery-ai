"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import AnswerInput from "@/components/AnswerInput";
import ReportSummary from "@/components/ReportSummary";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  generateLevelExam,
  getAcademyExams,
  getCertificates,
  submitAttempt,
  verifyCertificate,
  type AcademyExamStatus,
  type AttemptReport,
  type Certificate,
  type QuizQuestion,
} from "@/lib/api";

const COUNT = 12;
const SECONDS_PER_QUESTION = 60;
const PASS_MARK = 80;

type Phase = "list" | "run" | "report";

function formatTime(total: number): string {
  const m = Math.floor(total / 60);
  const s = total % 60;
  return `${m}:${s.toString().padStart(2, "0")}`;
}

function ExamRunner({
  token,
  level,
  title,
  questions,
  onDone,
  onAbort,
}: {
  token: string;
  level: number;
  title: string;
  questions: QuizQuestion[];
  onDone: (r: AttemptReport) => void;
  onAbort: () => void;
}) {
  const total = questions.length * SECONDS_PER_QUESTION;
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [left, setLeft] = useState(total);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const startRef = useRef(Date.now());
  const doneRef = useRef(false);
  const answersRef = useRef(answers);
  answersRef.current = answers;

  const submit = async () => {
    if (doneRef.current || busy) return;
    doneRef.current = true;
    setBusy(true);
    try {
      const report = await submitAttempt(token, {
        mode: "exam",
        title: `Academy L${level} exam`,
        answers: questions.map((q) => ({
          question_id: q.id,
          response: answersRef.current[q.id] ?? "",
        })),
        duration_seconds: Math.round((Date.now() - startRef.current) / 1000),
        meta: { academy_level: level },
      });
      onDone(report);
    } catch (e) {
      doneRef.current = false;
      setError(e instanceof ApiError ? e.message : "Could not submit the exam.");
    } finally {
      setBusy(false);
    }
  };
  const submitRef = useRef(submit);
  submitRef.current = submit;

  useEffect(() => {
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
  }, []);

  const answered = questions.filter((q) => (answers[q.id] ?? "").trim() !== "").length;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 bg-white p-3 text-sm dark:border-slate-700 dark:bg-slate-900">
        <span className="font-semibold">
          Level {level} exam — {title}
        </span>
        <span
          className={`font-mono font-bold ${left < 120 ? "text-red-600" : "text-violet-700 dark:text-violet-400"}`}
          role="timer"
        >
          {formatTime(left)}
        </span>
        <span className="ml-auto text-slate-500 dark:text-slate-400">
          {answered}/{questions.length} answered · pass mark {PASS_MARK}%
        </span>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {questions.map((q, i) => (
        <div
          key={q.id}
          className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
        >
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Q{i + 1} · {q.topic_slug} · level {q.difficulty}
          </p>
          <p className="mt-1 text-[15px] font-medium">{q.prompt}</p>
          <AnswerInput
            q={q}
            value={answers[q.id] ?? ""}
            onChange={(v) => setAnswers((a) => ({ ...a, [q.id]: v }))}
          />
        </div>
      ))}
      <div className="flex gap-2">
        <button
          type="button"
          onClick={() => void submitRef.current()}
          disabled={busy}
          className="rounded-md bg-violet-700 px-5 py-2.5 text-sm font-bold text-white hover:bg-violet-800 disabled:opacity-50"
        >
          {busy ? "Submitting…" : "Submit exam"}
        </button>
        <button
          type="button"
          onClick={onAbort}
          disabled={busy}
          className="rounded-md border border-slate-300 px-4 py-2.5 text-sm font-medium hover:bg-slate-100 disabled:opacity-50 dark:border-slate-600 dark:hover:bg-slate-800"
        >
          Abandon (no score saved)
        </button>
      </div>
    </div>
  );
}

export default function AcademyExamsPage() {
  const { token } = useAuth();
  const [phase, setPhase] = useState<Phase>("list");
  const [status, setStatus] = useState<AcademyExamStatus[] | null>(null);
  const [certs, setCerts] = useState<Certificate[]>([]);
  const [activeLevel, setActiveLevel] = useState(0);
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [report, setReport] = useState<AttemptReport | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [code, setCode] = useState("");
  const [verified, setVerified] = useState<Certificate | null>(null);
  const [verifyError, setVerifyError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!token) return;
    setError(null);
    try {
      const [s, c] = await Promise.all([getAcademyExams(token), getCertificates(token)]);
      setStatus(s);
      setCerts(c);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not load exams.");
    }
  }, [token]);

  useEffect(() => {
    void load();
  }, [load]);

  const start = async (level: number) => {
    if (!token) return;
    setBusy(true);
    setError(null);
    try {
      const qs = await generateLevelExam(token, level, COUNT);
      setActiveLevel(level);
      setQuestions(qs);
      setReport(null);
      setPhase("run");
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not start the exam.");
    } finally {
      setBusy(false);
    }
  };

  const check = async () => {
    setVerifyError(null);
    setVerified(null);
    if (!code.trim()) return;
    try {
      setVerified(await verifyCertificate(code));
    } catch {
      setVerifyError("No certificate found for that ID.");
    }
  };

  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Level exams need a sign-in</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Exam scores and certificates belong to your account.{" "}
          <Link href="/login" className="font-medium text-cyan-700 underline dark:text-cyan-400">
            Sign in
          </Link>{" "}
          to sit an exam.
        </p>
      </div>
    );
  }

  if (phase === "run") {
    const st = status?.find((s) => s.level === activeLevel);
    return (
      <ExamRunner
        token={token}
        level={activeLevel}
        title={st?.title ?? ""}
        questions={questions}
        onAbort={() => setPhase("list")}
        onDone={(r) => {
          setReport(r);
          setPhase("report");
          void load();
        }}
      />
    );
  }

  if (phase === "report" && report) {
    const passed = report.score_pct >= PASS_MARK;
    return (
      <div className="flex flex-col gap-4">
        <Link href="/academy" className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400">
          ← Academy
        </Link>
        <div
          className={`rounded-lg border p-5 ${passed ? "border-teal-700 bg-teal-50 dark:bg-slate-900" : "border-amber-600 bg-amber-50 dark:bg-slate-900"}`}
        >
          <h1 className="text-2xl font-bold tracking-tight">
            {passed ? `Level ${activeLevel} passed` : `Level ${activeLevel} not passed — keep going`}
          </h1>
          <p className="mt-1 text-slate-700 dark:text-slate-300">
            {report.score_pct}% — the pass mark is {PASS_MARK}%.
            {report.certificate && (
              <>
                {" "}Certificate issued:{" "}
                <span className="font-mono font-bold">{report.certificate}</span>
              </>
            )}
          </p>
          <button
            type="button"
            onClick={() => setPhase("list")}
            className="mt-3 rounded-md bg-violet-700 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-800"
          >
            Back to exams
          </button>
        </div>
        <ReportSummary report={report} />
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <Link href="/academy" className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400">
          ← Academy
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">Level examinations</h1>
        <p className="mt-1 max-w-2xl text-slate-600 dark:text-slate-400">
          One {COUNT}-question timed exam per level, drawn from that level's
          topics. Score {PASS_MARK}% or higher to pass and earn a verifiable
          certificate. Every attempt is graded server-side.
        </p>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {!status ? (
        <p className="text-slate-600 dark:text-slate-400">Loading exam status…</p>
      ) : (
        <ol className="grid gap-3 md:grid-cols-2">
          {status.map((s) => (
            <li
              key={s.level}
              className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
            >
              <p className="font-semibold">
                <span className="mr-2 inline-block rounded-md bg-slate-900 px-2 py-0.5 font-mono text-xs text-white">
                  L{s.level}
                </span>
                {s.title}
              </p>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
                {s.attempts === 0
                  ? "Not attempted yet."
                  : `${s.attempts} attempt${s.attempts === 1 ? "" : "s"} · best ${s.best_score}%`}
                {s.passed && (
                  <span className="ml-2 rounded-full bg-teal-700 px-2 py-0.5 text-xs font-semibold text-white">
                    Passed
                  </span>
                )}
              </p>
              {s.certificate && (
                <p className="mt-1 font-mono text-sm font-bold text-violet-700 dark:text-violet-400">
                  {s.certificate}
                </p>
              )}
              <button
                type="button"
                onClick={() => void start(s.level)}
                disabled={busy}
                className="mt-3 rounded-md bg-violet-700 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-800 disabled:opacity-50"
              >
                {busy ? "Starting…" : s.attempts === 0 ? "Sit the exam" : "Retake the exam"}
              </button>
            </li>
          ))}
        </ol>
      )}

      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="text-base font-semibold">My certificates ({certs.length}/6)</h2>
        {certs.length === 0 ? (
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            No certificates yet — pass a level exam to earn your first.
          </p>
        ) : (
          <ul className="mt-2 flex flex-col gap-2 text-sm">
            {certs.map((c) => (
              <li key={c.verify_id} className="flex flex-wrap items-center gap-2">
                <span className="font-semibold">Level {c.level}</span>
                <span className="font-mono font-bold text-violet-700 dark:text-violet-400">
                  {c.verify_id}
                </span>
                <span className="text-slate-500 dark:text-slate-400">
                  {c.score_pct}% · {c.issued_at.slice(0, 10)}
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="text-base font-semibold">Verify a certificate</h2>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          Anyone with a certificate ID can confirm it here.
        </p>
        <div className="mt-2 flex max-w-md gap-2">
          <input
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder="XS-XXXXXXXX"
            aria-label="Certificate ID"
            className="min-w-0 flex-1 rounded-md border border-slate-300 bg-white px-3 py-2 font-mono text-sm dark:border-slate-600 dark:bg-slate-900"
          />
          <button
            type="button"
            onClick={() => void check()}
            className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
          >
            Verify
          </button>
        </div>
        {verifyError && <p className="mt-2 text-sm text-red-600">{verifyError}</p>}
        {verified && (
          <p className="mt-2 text-sm text-slate-700 dark:text-slate-300">
            Valid: Level {verified.level} · {verified.score_pct}% · issued{" "}
            {verified.issued_at.slice(0, 10)} · {verified.display_name || "academy graduate"}.
          </p>
        )}
      </section>
    </div>
  );
}

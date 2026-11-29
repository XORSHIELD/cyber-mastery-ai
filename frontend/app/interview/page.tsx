"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import MicButton from "@/components/MicButton";
import SpeakButton from "@/components/SpeakButton";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  followup,
  generateInterview,
  getRoles,
  saveTranscript,
  submitAttempt,
  type FollowupOut,
  type GradedAnswer,
  type InterviewRole,
  type QuizQuestion,
} from "@/lib/api";

interface Round {
  question: QuizQuestion;
  graded: GradedAnswer;
}

function InterviewSetup({
  token,
  onStart,
}: {
  token: string;
  onStart: (role: string, qs: QuizQuestion[]) => void;
}) {
  const [roles, setRoles] = useState<InterviewRole[] | null>(null);
  const [role, setRole] = useState("");
  const [count, setCount] = useState(5);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getRoles()
      .then((r) => {
        setRoles(r);
        setRole((s) => s || r[0]?.slug || "");
      })
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load roles."),
      );
  }, []);

  const start = async () => {
    if (busy || !role) return;
    setBusy(true);
    setError(null);
    try {
      const pack = await generateInterview(token, { role, count });
      if (pack.questions.length === 0) {
        setError("No questions for that role yet.");
        return;
      }
      onStart(role, pack.questions);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not start interview.");
    } finally {
      setBusy(false);
    }
  };

  if (!roles) {
    return <p className="text-slate-600 dark:text-slate-400">{error ?? "Loading…"}</p>;
  }

  return (
    <div className="flex max-w-2xl flex-col gap-4 rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
      <label className="block text-sm">
        <span className="font-semibold">Role you are preparing for</span>
        <select
          value={role}
          onChange={(e) => setRole(e.target.value)}
          className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-900"
        >
          {roles.map((r) => (
            <option key={r.slug} value={r.slug}>
              {r.title}
            </option>
          ))}
        </select>
      </label>
      <label className="block text-sm">
        <span className="font-semibold">Questions</span>
        <select
          value={count}
          onChange={(e) => setCount(Number(e.target.value))}
          className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-900"
        >
          {[3, 5, 8, 10].map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </label>
      <p className="text-sm text-slate-500 dark:text-slate-400">
        Listen to each question, answer aloud or in writing, and get instant
        feedback on accuracy and completeness.
      </p>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <button
        type="button"
        onClick={() => void start()}
        disabled={busy || !role}
        className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
      >
        {busy ? "Preparing…" : "Start interview"}
      </button>
    </div>
  );
}

function InterviewSession({
  token,
  role,
  questions,
  onDone,
}: {
  token: string;
  role: string;
  questions: QuizQuestion[];
  onDone: (rounds: Round[]) => void;
}) {
  const [index, setIndex] = useState(0);
  const [response, setResponse] = useState("");
  const [spoken, setSpoken] = useState(false);
  const [graded, setGraded] = useState<GradedAnswer | null>(null);
  const [rounds, setRounds] = useState<Round[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fu, setFu] = useState<FollowupOut | null>(null);
  const [fuResponse, setFuResponse] = useState("");
  const [fuBusy, setFuBusy] = useState(false);
  const q = questions[index];

  const coveredFrom = (g: GradedAnswer): string[] =>
    g.rubric_scores
      ? Object.entries(g.rubric_scores.items)
          .filter(([, pts]) => pts > 0)
          .map(([label]) => label)
      : [];

  const askFollowup = async (answer: string, covered: string[]) => {
    if (!q || fuBusy) return;
    setFuBusy(true);
    setError(null);
    try {
      const out = await followup(token, {
        question_id: q.id,
        response: answer,
        covered_labels: covered,
      });
      setFu(out);
      setFuResponse("");
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not get a follow-up.");
    } finally {
      setFuBusy(false);
    }
  };

  const submit = async () => {
    if (!response.trim() || busy || !q) return;
    setBusy(true);
    setError(null);
    try {
      const report = await submitAttempt(token, {
        mode: "interview",
        title: `interview: ${role}`,
        answers: [{ question_id: q.id, response: response.trim() }],
        meta: { role },
      });
      const g = report.answers[0];
      if (g) {
        setGraded(g);
        setRounds((r) => [...r, { question: q, graded: g }]);
        if (spoken) {
          saveTranscript(token, {
            kind: "answer",
            text: response.trim(),
            attempt_id: report.attempt_id,
          }).catch(() => {});
        }
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not submit answer.");
    } finally {
      setBusy(false);
    }
  };

  const next = () => {
    if (index + 1 >= questions.length) {
      onDone(rounds);
      return;
    }
    setIndex(index + 1);
    setResponse("");
    setSpoken(false);
    setGraded(null);
    setFu(null);
    setFuResponse("");
    setError(null);
  };

  if (!q) return null;

  return (
    <div className="flex max-w-2xl flex-col gap-4">
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-2">
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Question {index + 1} of {questions.length} · {q.topic_slug}
          </p>
          <SpeakButton text={q.prompt} label="Hear question" />
        </div>
        <p className="mt-2 text-lg font-medium">{q.prompt}</p>
        {!graded ? (
          <>
            <textarea
              value={response}
              onChange={(e) => setResponse(e.target.value)}
              rows={4}
              placeholder="Answer as you would in the interview (or dictate it)…"
              aria-label="Your interview answer"
              className="mt-3 w-full rounded-md border border-slate-300 bg-white p-2 text-[15px] dark:border-slate-600 dark:bg-slate-900"
            />
            <div className="mt-2 flex flex-wrap gap-2">
              <MicButton
                onText={(t) => {
                  setSpoken(true);
                  setResponse(t);
                }}
                onError={setError}
              />
              <button
                type="button"
                onClick={() => void submit()}
                disabled={busy || !response.trim()}
                className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
              >
                {busy ? "Grading…" : "Submit answer"}
              </button>
            </div>
          </>
        ) : (
          <div className="mt-3 rounded-md bg-slate-50 p-3 text-sm dark:bg-slate-800">
            <p
              className={
                graded.correct
                  ? "font-semibold text-teal-700 dark:text-teal-400"
                  : "font-semibold text-amber-700 dark:text-amber-400"
              }
            >
              {graded.points}/{graded.max_points} points —{" "}
              {graded.correct ? "strong answer." : "needs work."}
            </p>
            <p className="mt-1">{graded.feedback}</p>
            {graded.explanation && (
              <p className="mt-1 text-slate-600 dark:text-slate-400">{graded.explanation}</p>
            )}
            {!graded.correct && graded.correct_answer && (
              <p className="mt-1 text-slate-600 dark:text-slate-400">
                Strong answers cover: {graded.correct_answer}
              </p>
            )}
            {!fu ? (
              <button
                type="button"
                onClick={() => void askFollowup(response, coveredFrom(graded))}
                disabled={fuBusy}
                className="mt-3 rounded-md border border-cyan-700 px-4 py-2 text-sm font-semibold text-cyan-700 hover:bg-cyan-50 disabled:opacity-50 dark:text-cyan-400 dark:hover:bg-slate-800"
              >
                {fuBusy ? "Thinking…" : "Follow up on gaps"}
              </button>
            ) : fu.followup_prompt ? (
              <div className="mt-3 rounded-md border border-cyan-700/40 bg-cyan-50 p-3 dark:border-cyan-500/40 dark:bg-slate-800">
                <div className="flex items-start justify-between gap-2">
                  <p className="text-sm font-medium">{fu.followup_prompt}</p>
                  <SpeakButton text={fu.followup_prompt} />
                </div>
                <textarea
                  value={fuResponse}
                  onChange={(e) => setFuResponse(e.target.value)}
                  rows={3}
                  placeholder="Answer the follow-up (or dictate it)…"
                  aria-label="Your follow-up answer"
                  className="mt-2 w-full rounded-md border border-slate-300 bg-white p-2 text-sm dark:border-slate-600 dark:bg-slate-900"
                />
                <div className="mt-2">
                  <MicButton onText={setFuResponse} onError={setError} />
                </div>
                <button
                  type="button"
                  onClick={() => void askFollowup(fuResponse, fu.covered)}
                  disabled={fuBusy || !fuResponse.trim()}
                  className="mt-2 rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
                >
                  {fuBusy ? "Grading…" : "Answer follow-up"}
                </button>
              </div>
            ) : (
              <p className="mt-3 text-sm font-semibold text-teal-700 dark:text-teal-400">
                Fully covered — nice. ({fu.covered.length} points addressed.)
              </p>
            )}
            <button
              type="button"
              onClick={next}
              className="mt-3 rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
            >
              {index + 1 >= questions.length ? "See summary" : "Next question"}
            </button>
          </div>
        )}
        {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
      </div>
    </div>
  );
}

function InterviewSummary({ rounds, onRetry }: { rounds: Round[]; onRetry: () => void }) {
  const avg =
    rounds.length === 0
      ? 0
      : Math.round((rounds.reduce((s, r) => s + r.graded.points, 0) / rounds.length) * 100);
  return (
    <div className="flex max-w-2xl flex-col gap-4">
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="text-xl font-bold">Interview complete — {avg}%</h2>
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          {rounds.filter((r) => r.graded.correct).length}/{rounds.length} strong answers.
        </p>
        <button
          type="button"
          onClick={onRetry}
          className="mt-3 rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          New interview
        </button>
      </div>
      {rounds.map((r, i) => (
        <div
          key={r.question.id}
          className="rounded-lg border border-slate-200 bg-white p-4 text-sm dark:border-slate-700 dark:bg-slate-900"
        >
          <p className="font-semibold">
            Q{i + 1} — {r.graded.points}/{r.graded.max_points}{" "}
            <span
              className={
                r.graded.correct
                  ? "text-teal-700 dark:text-teal-400"
                  : "text-amber-700 dark:text-amber-400"
              }
            >
              {r.graded.correct ? "Strong" : "Review"}
            </span>
          </p>
          <p className="mt-1 text-slate-700 dark:text-slate-300">{r.question.prompt}</p>
          <p className="mt-1 text-slate-600 dark:text-slate-400">{r.graded.feedback}</p>
        </div>
      ))}
    </div>
  );
}

export default function InterviewPage() {
  const { token, loading } = useAuth();
  const [stage, setStage] = useState<"setup" | "run" | "done">("setup");
  const [role, setRole] = useState("");
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [rounds, setRounds] = useState<Round[]>([]);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Interview coach</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to practise spoken technical interviews.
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
        <h1 className="text-2xl font-bold tracking-tight">Interview coach</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Role-based questions with instant feedback on accuracy and completeness.
        </p>
      </div>
      {stage === "setup" && (
        <InterviewSetup
          token={token}
          onStart={(r, qs) => {
            setRole(r);
            setQuestions(qs);
            setRounds([]);
            setStage("run");
          }}
        />
      )}
      {stage === "run" && (
        <InterviewSession
          token={token}
          role={role}
          questions={questions}
          onDone={(r) => {
            setRounds(r);
            setStage("done");
          }}
        />
      )}
      {stage === "done" && <InterviewSummary rounds={rounds} onRetry={() => setStage("setup")} />}
    </div>
  );
}

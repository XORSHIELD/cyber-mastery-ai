"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  getSim,
  submitSim,
  type SimDetail,
  type SimReport,
} from "@/lib/api";

function Artifact({ text }: { text: string }) {
  if (!text.trim()) return null;
  const clean = text.replace(/```/g, "").trim();
  return (
    <pre className="mt-2 overflow-x-auto rounded-md bg-slate-950 p-3 font-mono text-[13px] leading-relaxed text-slate-100 dark:bg-black">
      {clean}
    </pre>
  );
}

function SimRunner({ token, sim }: { token: string; sim: SimDetail }) {
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [report, setReport] = useState<SimReport | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const startRef = useRef(Date.now());
  const step = sim.steps[index];

  const submit = async () => {
    if (busy) return;
    setBusy(true);
    setError(null);
    try {
      const r = await submitSim(token, sim.slug, {
        answers: sim.steps.map((s) => ({
          index: s.index,
          response: answers[s.index] ?? "",
        })),
        duration_seconds: Math.round((Date.now() - startRef.current) / 1000),
      });
      setReport(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not submit simulation.");
    } finally {
      setBusy(false);
    }
  };

  const backHref = sim.category === "Academy Lab" ? "/academy/labs" : "/sims";
  const backLabel = sim.category === "Academy Lab" ? "All academy labs" : "All simulations";

  if (report) {
    return (
      <div className="flex flex-col gap-4">
        <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
          <h2 className="text-xl font-bold">
            Score: {report.score_pct}% · {report.band}
          </h2>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            {report.points}/{report.max_points} points · +{report.xp_earned} XP
            {report.badges_earned.length > 0 &&
              ` · badges: ${report.badges_earned.join(", ")}`}
          </p>
          <Link
            href={backHref}
            className="mt-3 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
          >
            {backLabel}
          </Link>
        </div>
        {report.steps.map((g) => (
          <div
            key={g.index}
            className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
          >
            <p className="text-sm font-semibold">
              Step {g.index + 1} — {g.points}/{g.max_points} points{" "}
              <span
                className={
                  g.correct
                    ? "text-teal-700 dark:text-teal-400"
                    : "text-amber-700 dark:text-amber-400"
                }
              >
                {g.correct ? "Correct call" : "Review"}
              </span>
            </p>
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
              Your call: {g.response || "(blank)"}
            </p>
            <p className="mt-1 text-sm">{g.feedback}</p>
            {g.debrief && (
              <p className="mt-1 text-sm text-slate-700 dark:text-slate-300">
                Debrief: {g.debrief}
              </p>
            )}
          </div>
        ))}
      </div>
    );
  }

  if (!step) return null;

  return (
    <div className="flex max-w-2xl flex-col gap-4">
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Step {index + 1} of {sim.steps.length} · {step.points} points
        </p>
        <p className="mt-2 text-[15px] font-medium">{step.prompt}</p>
        <Artifact text={step.artifact_md} />
        {step.options ? (
          <div className="mt-3 flex flex-col gap-1.5">
            {step.options.map((c) => (
              <label
                key={c}
                className="flex cursor-pointer items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-1.5 text-sm dark:border-slate-600 dark:bg-slate-900"
              >
                <input
                  type="radio"
                  name={`sim-${step.index}`}
                  value={c}
                  checked={(answers[step.index] ?? "") === c}
                  onChange={() => setAnswers((a) => ({ ...a, [step.index]: c }))}
                  className="accent-cyan-700"
                />
                {c}
              </label>
            ))}
          </div>
        ) : (
          <textarea
            value={answers[step.index] ?? ""}
            onChange={(e) => setAnswers((a) => ({ ...a, [step.index]: e.target.value }))}
            rows={3}
            placeholder="Type your call…"
            aria-label={`Answer for step ${index + 1}`}
            className="mt-3 w-full rounded-md border border-slate-300 bg-white p-2 text-sm dark:border-slate-600 dark:bg-slate-900"
          />
        )}
        {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
        <div className="mt-3 flex gap-2">
          {index > 0 && (
            <button
              type="button"
              onClick={() => setIndex(index - 1)}
              className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium hover:bg-slate-100 dark:border-slate-600 dark:hover:bg-slate-800"
            >
              Back
            </button>
          )}
          {index + 1 < sim.steps.length ? (
            <button
              type="button"
              onClick={() => setIndex(index + 1)}
              className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
            >
              Next
            </button>
          ) : (
            <button
              type="button"
              onClick={() => void submit()}
              disabled={busy}
              className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
            >
              {busy ? "Grading…" : "Finish simulation"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export default function SimDetailPage({ params }: { params: { slug: string } }) {
  const { token, loading } = useAuth();
  const [sim, setSim] = useState<SimDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getSim(params.slug)
      .then(setSim)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load simulation."),
      );
  }, [params.slug]);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }

  if (error || (sim === null && error === null)) {
    if (error) {
      return (
        <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
          <h1 className="text-xl font-bold">Simulation not found</h1>
          <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
          <Link
            href="/sims"
            className="mt-4 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
          >
            All simulations
          </Link>
        </div>
      );
    }
    return <p className="text-slate-600 dark:text-slate-400">Loading simulation…</p>;
  }

  if (!token || !sim) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">{sim?.title ?? "Simulation"}</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          {sim?.briefing ?? ""}
        </p>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to run this simulation and record your score.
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

  const backHref = sim.category === "Academy Lab" ? "/academy/labs" : "/sims";
  const backLabel = sim.category === "Academy Lab" ? "← Academy labs" : "← All simulations";

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link
          href={backHref}
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          {backLabel}
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">{sim.title}</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">{sim.briefing}</p>
      </div>
      <SimRunner token={token} sim={sim} />
    </div>
  );
}

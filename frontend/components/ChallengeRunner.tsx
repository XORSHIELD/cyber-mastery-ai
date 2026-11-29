"use client";

import { useRef, useState } from "react";
import AnswerInput from "./AnswerInput";
import MicButton from "./MicButton";
import ReportSummary from "./ReportSummary";
import SpeakButton from "./SpeakButton";
import {
  ApiError,
  saveTranscript,
  submitAttempt,
  type AttemptReport,
  type QuizQuestion,
} from "@/lib/api";

export interface ChallengePack {
  sections: { key: string; label: string; question_ids: number[] }[];
  questions: QuizQuestion[];
}

/** Shared runner for the daily and weekly challenges. */
export default function ChallengeRunner({
  token,
  mode,
  period,
  periodKey,
  pack,
  doneBlurb,
}: {
  token: string;
  mode: string;
  period: string;
  periodKey: "day" | "week";
  pack: ChallengePack;
  doneBlurb: string;
}) {
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [report, setReport] = useState<AttemptReport | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const startRef = useRef(Date.now());
  const spokenRef = useRef<Set<number>>(new Set());
  const byId = new Map(pack.questions.map((q) => [q.id, q]));

  const submit = async () => {
    if (busy) return;
    setBusy(true);
    setError(null);
    try {
      const payload = pack.questions.map((q) => ({
        question_id: q.id,
        response: answers[q.id] ?? "",
      }));
      const r = await submitAttempt(token, {
        mode,
        title: `${mode} ${period}`,
        answers: payload,
        duration_seconds: Math.round((Date.now() - startRef.current) / 1000),
        meta: { [periodKey]: period },
      });
      for (const item of payload) {
        if (spokenRef.current.has(item.question_id) && item.response.trim()) {
          saveTranscript(token, {
            kind: "answer",
            text: item.response.trim(),
            attempt_id: r.attempt_id,
          }).catch(() => {});
        }
      }
      setReport(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not submit answers.");
    } finally {
      setBusy(false);
    }
  };

  if (report) {
    return <ReportSummary report={report} />;
  }

  let n = 0;
  return (
    <div className="flex flex-col gap-6">
      {pack.sections.map((s) => (
        <section key={s.key}>
          <h2 className="mb-2 text-base font-semibold">{s.label}</h2>
          <div className="flex flex-col gap-4">
            {s.question_ids.map((id) => {
              const q = byId.get(id);
              if (!q) return null;
              n += 1;
              const label = `Q${n}`;
              return (
                <div
                  key={id}
                  className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
                >
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-sm text-slate-500 dark:text-slate-400">
                      {label} · {q.topic_slug} · level {q.difficulty}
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
              );
            })}
          </div>
        </section>
      ))}
      {error && <p className="text-sm text-red-600">{error}</p>}
      <div>
        <button
          type="button"
          onClick={() => void submit()}
          disabled={busy}
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
        >
          {busy ? "Marking…" : "Submit challenge"}
        </button>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">{doneBlurb}</p>
      </div>
    </div>
  );
}

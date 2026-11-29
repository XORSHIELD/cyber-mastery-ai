"use client";

import type { QuizQuestion } from "@/lib/api";

/** Per-format answer input shared by quiz, daily, and weekly runners. */
export default function AnswerInput({
  q,
  value,
  onChange,
  mic,
}: {
  q: QuizQuestion;
  value: string;
  onChange: (v: string) => void;
  mic?: React.ReactNode;
}) {
  const choices = q.qtype === "tf" ? ["True", "False"] : q.options;
  if (choices) {
    return (
      <div className="mt-2 flex flex-col gap-1.5">
        {choices.map((c) => (
          <label
            key={c}
            className="flex cursor-pointer items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-1.5 text-sm dark:border-slate-600 dark:bg-slate-900"
          >
            <input
              type="radio"
              name={`q-${q.id}`}
              value={c}
              checked={value === c}
              onChange={() => onChange(c)}
              className="accent-cyan-700"
            />
            {c}
          </label>
        ))}
      </div>
    );
  }
  if (q.qtype === "fill" || q.qtype === "command") {
    return (
      <>
        <input
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={q.qtype === "command" ? "Type the command…" : "Type or dictate your answer…"}
          aria-label={`Answer for question ${q.id}`}
          className="mt-2 w-full rounded-md border border-slate-300 bg-white px-3 py-2 font-mono text-sm dark:border-slate-600 dark:bg-slate-900"
        />
        {mic && <div className="mt-2">{mic}</div>}
      </>
    );
  }
  return (
    <>
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        rows={3}
        placeholder="Answer in your own words (or dictate it)…"
        aria-label={`Answer for question ${q.id}`}
        className="mt-2 w-full rounded-md border border-slate-300 bg-white p-2 text-sm dark:border-slate-600 dark:bg-slate-900"
      />
      {mic && <div className="mt-2">{mic}</div>}
    </>
  );
}

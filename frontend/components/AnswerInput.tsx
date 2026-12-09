"use client";

import { useState } from "react";
import type { QuizQuestion } from "@/lib/api";

/** Match input: one dropdown per left item. Value: "0:1,1:0,...". */
function MatchInput({
  q,
  left,
  right,
  value,
  onChange,
}: {
  q: QuizQuestion;
  left: string[];
  right: string[];
  value: string;
  onChange: (v: string) => void;
}) {
  const current: Record<string, string> = {};
  for (const chunk of value.split(",")) {
    const [a, b] = chunk.split(":");
    if (a !== undefined && b !== undefined && a.trim() !== "" && b.trim() !== "") {
      current[a.trim()] = b.trim();
    }
  }
  const setPair = (li: number, ri: string) => {
    const next = { ...current };
    if (ri === "") delete next[String(li)];
    else next[String(li)] = ri;
    onChange(
      Object.keys(next)
        .map(Number)
        .sort((a, b) => a - b)
        .map((k) => `${k}:${next[String(k)]}`)
        .join(","),
    );
  };
  return (
    <div className="mt-2 flex flex-col gap-2">
      {left.map((item, li) => (
        <label
          key={li}
          className="flex flex-col gap-1 rounded-md border border-slate-200 bg-white px-3 py-2 text-sm sm:flex-row sm:items-center sm:gap-3 dark:border-slate-600 dark:bg-slate-900"
        >
          <span className="font-medium sm:w-40 sm:shrink-0">{item}</span>
          <select
            value={current[String(li)] ?? ""}
            onChange={(e) => setPair(li, e.target.value)}
            aria-label={`Match for ${item} (question ${q.id})`}
            className="min-w-0 flex-1 rounded-md border border-slate-300 bg-white px-2 py-1.5 text-sm dark:border-slate-600 dark:bg-slate-900"
          >
            <option value="">— choose —</option>
            {right.map((r, ri) => (
              <option key={ri} value={String(ri)}>
                {r}
              </option>
            ))}
          </select>
        </label>
      ))}
    </div>
  );
}

/** Order input: move steps up/down. Value: indices in claimed order. */
function OrderInput({
  q,
  steps,
  value,
  onChange,
}: {
  q: QuizQuestion;
  steps: string[];
  value: string;
  onChange: (v: string) => void;
}) {
  const [order, setOrder] = useState<number[]>(() => {
    const parsed = value
      .split(",")
      .map((x) => Number(x.trim()))
      .filter((n) => Number.isInteger(n) && n >= 0 && n < steps.length);
    return parsed.length === steps.length
      ? parsed
      : steps.map((_, i) => i);
  });
  const move = (pos: number, dir: -1 | 1) => {
    const j = pos + dir;
    if (j < 0 || j >= order.length) return;
    const next = [...order];
    [next[pos], next[j]] = [next[j], next[pos]];
    setOrder(next);
    onChange(next.join(","));
  };
  return (
    <ol className="mt-2 flex flex-col gap-1.5">
      {order.map((si, pos) => (
        <li
          key={si}
          className="flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-1.5 text-sm dark:border-slate-600 dark:bg-slate-900"
        >
          <span className="w-6 shrink-0 font-mono font-bold text-slate-500 dark:text-slate-400">
            {pos + 1}
          </span>
          <span className="min-w-0 flex-1">{steps[si]}</span>
          <button
            type="button"
            onClick={() => move(pos, -1)}
            disabled={pos === 0}
            aria-label={`Move step ${pos + 1} up (question ${q.id})`}
            className="rounded border border-slate-300 px-2 py-0.5 font-mono hover:bg-slate-100 disabled:opacity-30 dark:border-slate-600 dark:hover:bg-slate-800"
          >
            ↑
          </button>
          <button
            type="button"
            onClick={() => move(pos, 1)}
            disabled={pos === order.length - 1}
            aria-label={`Move step ${pos + 1} down (question ${q.id})`}
            className="rounded border border-slate-300 px-2 py-0.5 font-mono hover:bg-slate-100 disabled:opacity-30 dark:border-slate-600 dark:hover:bg-slate-800"
          >
            ↓
          </button>
        </li>
      ))}
    </ol>
  );
}

/** Per-format answer input shared by quiz, daily, weekly, exams and sprints. */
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
  if (q.qtype === "match" && q.options && !Array.isArray(q.options)) {
    return (
      <MatchInput
        q={q}
        left={q.options.left}
        right={q.options.right}
        value={value}
        onChange={onChange}
      />
    );
  }
  if (q.qtype === "order" && Array.isArray(q.options)) {
    return <OrderInput q={q} steps={q.options} value={value} onChange={onChange} />;
  }
  const choices = q.qtype === "tf" ? ["True", "False"] : q.options;
  if (choices) {
    return (
      <div className="mt-2 flex flex-col gap-1.5">
        {(Array.isArray(choices) ? choices : []).map((c) => (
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

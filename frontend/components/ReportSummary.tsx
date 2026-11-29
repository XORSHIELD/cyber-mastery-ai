"use client";

import type { ReactNode } from "react";
import type { AttemptReport } from "@/lib/api";

/** Score header + per-answer review shared by quiz, daily, and weekly. */
function bandStyle(band: string): string {
  if (band.startsWith("Outstanding"))
    return "bg-teal-700 text-white dark:bg-teal-600";
  if (band.startsWith("Very Good"))
    return "bg-cyan-700 text-white dark:bg-cyan-600";
  if (band.startsWith("Good"))
    return "bg-blue-700 text-white dark:bg-blue-600";
  if (band.startsWith("Average"))
    return "bg-amber-500 text-white dark:bg-amber-600";
  return "bg-red-600 text-white dark:bg-red-500";
}

function BandChip({ band }: { band: string }) {
  return (
    <span
      className={`mt-2 inline-block rounded-full px-3 py-1 text-xs font-semibold ${bandStyle(band)}`}
    >
      {band}
    </span>
  );
}

export default function ReportSummary({
  report,
  actions,
}: {
  report: AttemptReport;
  actions?: ReactNode;
}) {
  return (
    <div className="flex flex-col gap-4">
      <div className="rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="text-xl font-bold tabular-nums">
          Score: {report.score_pct}% · {report.band}
        </h2>
        <BandChip band={report.band} />
        <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
          {report.correct_count}/{report.num_questions} points · +{report.xp_earned} XP
          {report.badges_earned.length > 0 && ` · badges: ${report.badges_earned.join(", ")}`}
        </p>
        {report.recommendations.length > 0 && (
          <ul className="mt-2 list-inside list-disc text-sm text-slate-700 dark:text-slate-300">
            {report.recommendations.map((r, i) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
        )}
        {actions && <div className="mt-3">{actions}</div>}
      </div>
      {report.answers.map((a, i) => (
        <div
          key={a.question_id}
          className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
        >
          <p className="text-sm font-semibold">
            Q{i + 1} — {a.points}/{a.max_points} points{" "}
            <span
              className={
                a.correct
                  ? "text-teal-700 dark:text-teal-400"
                  : "text-amber-700 dark:text-amber-400"
              }
            >
              {a.correct ? "Correct" : "Review"}
            </span>
          </p>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
            Your answer: {a.response || "(blank)"}
          </p>
          <p className="mt-1 text-sm">{a.feedback}</p>
          {a.explanation && (
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{a.explanation}</p>
          )}
          {!a.correct && a.correct_answer && (
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
              Correct answer: {a.correct_answer}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}

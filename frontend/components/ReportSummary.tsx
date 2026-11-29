"use client";

import type { ReactNode } from "react";
import type { AttemptReport } from "@/lib/api";

/** Score header + per-answer review shared by quiz, daily, and weekly. */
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
        <h2 className="text-xl font-bold">
          Score: {report.score_pct}% · {report.band}
        </h2>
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

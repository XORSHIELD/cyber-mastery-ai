"use client";

import { useState } from "react";
import Markdown from "./Markdown";

const SECTIONS = [
  { key: "simple", heading: "## Simple explanation", label: "Simple" },
  { key: "technical", heading: "## Technical explanation", label: "Technical" },
  { key: "expert", heading: "## Expert explanation", label: "Expert" },
] as const;

/** Split a lesson body on the three explanation headings, if all present. */
function splitSections(body: string): Record<string, string> | null {
  const idx = SECTIONS.map((s) => body.indexOf(s.heading));
  if (idx.some((i) => i === -1)) return null;
  if (!(idx[0] < idx[1] && idx[1] < idx[2])) return null;
  return {
    simple: body.slice(idx[0] + SECTIONS[0].heading.length, idx[1]).trim(),
    technical: body.slice(idx[1] + SECTIONS[1].heading.length, idx[2]).trim(),
    expert: body.slice(idx[2] + SECTIONS[2].heading.length).trim(),
  };
}

/** Lesson body with Simple / Technical / Expert tabs when the lesson
 *  is authored with all three sections; plain rendering otherwise. */
export default function LessonTabs({ body }: { body: string }) {
  const [tab, setTab] = useState<(typeof SECTIONS)[number]["key"]>("simple");
  const sections = splitSections(body);
  if (!sections) {
    return <Markdown text={body} />;
  }
  return (
    <div>
      <div className="flex gap-2" role="tablist" aria-label="Explanation depth">
        {SECTIONS.map((s) => (
          <button
            key={s.key}
            type="button"
            role="tab"
            aria-selected={tab === s.key}
            onClick={() => setTab(s.key)}
            className={
              tab === s.key
                ? "rounded-md bg-violet-700 px-4 py-1.5 text-sm font-semibold text-white"
                : "rounded-md border border-slate-300 px-4 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-800"
            }
          >
            {s.label}
          </button>
        ))}
      </div>
      <div className="mt-2" role="tabpanel">
        <Markdown text={sections[tab]} />
      </div>
    </div>
  );
}

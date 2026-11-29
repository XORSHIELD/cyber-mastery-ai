"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError, getTopics, type Topic } from "@/lib/api";

export default function TopicsPage() {
  const [topics, setTopics] = useState<Topic[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getTopics()
      .then(setTopics)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load topics."),
      );
  }, []);

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load topics</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
      </div>
    );
  }

  if (!topics) {
    return <p className="text-slate-600 dark:text-slate-400">Loading topics…</p>;
  }

  const byCategory = topics.reduce<Record<string, Topic[]>>((acc, t) => {
    (acc[t.category] ??= []).push(t);
    return acc;
  }, {});

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Topic library</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {topics.length} original topics. Open one to read its lessons.
        </p>
      </div>
      {Object.entries(byCategory).map(([category, list]) => (
        <section key={category}>
          <h2 className="mb-2 text-lg font-semibold">{category}</h2>
          <ul className="grid gap-3 md:grid-cols-2">
            {list.map((t) => (
              <li
                key={t.slug}
                className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
              >
                <Link
                  href={`/topics/${t.slug}`}
                  className="font-semibold text-cyan-700 underline dark:text-cyan-400"
                >
                  {t.title}
                </Link>
                <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
                  {t.description}
                </p>
                <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">
                  {t.level} · {t.lesson_count} lessons · {t.question_count} questions
                </p>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

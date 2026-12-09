"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import LessonTabs from "@/components/LessonTabs";
import { ApiError, getTopic, type Lesson, type TopicDetail } from "@/lib/api";

export default function TopicDetailPage({
  params,
}: {
  params: { slug: string };
}) {
  const [detail, setDetail] = useState<TopicDetail | null>(null);
  const [active, setActive] = useState<Lesson | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getTopic(params.slug)
      .then((d) => {
        setDetail(d);
        setActive(d.lessons[0] ?? null);
      })
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load topic."),
      );
  }, [params.slug]);

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Topic not found</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
        <Link
          href="/topics"
          className="mt-4 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          Back to topics
        </Link>
      </div>
    );
  }

  if (!detail) {
    return <p className="text-slate-600 dark:text-slate-400">Loading topic…</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <Link
          href="/topics"
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          ← All topics
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">
          {detail.topic.title}
        </h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {detail.topic.description}
        </p>
      </div>
      <div className="grid gap-6 lg:grid-cols-3">
        <nav
          aria-label="Lessons"
          className="flex flex-col gap-2 lg:col-span-1"
        >
          {detail.lessons.length === 0 && (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Lessons for this topic are being written.
            </p>
          )}
          {detail.lessons.map((l) => (
            <button
              key={l.id}
              type="button"
              onClick={() => setActive(l)}
              aria-current={active?.id === l.id ? "true" : undefined}
              className={
                active?.id === l.id
                  ? "rounded-lg border border-cyan-700 bg-cyan-50 p-3 text-left text-sm font-semibold dark:border-cyan-500 dark:bg-slate-800"
                  : "rounded-lg border border-slate-200 bg-white p-3 text-left text-sm hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:hover:bg-slate-800"
              }
            >
              {l.title}
            </button>
          ))}
        </nav>
        <article className="rounded-lg border border-slate-200 bg-white p-5 lg:col-span-2 dark:border-slate-700 dark:bg-slate-900">
          {!active ? (
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Select a lesson to start reading.
            </p>
          ) : (
            <>
              <h2 className="text-xl font-bold">{active.title}</h2>
              <div className="text-[15px] leading-relaxed text-slate-800 dark:text-slate-200">
                <LessonTabs key={active.id} body={active.body_md} />
              </div>
              <div className="mt-4 flex flex-wrap gap-2">
                <Link
                  href={`/tutor?topic=${detail.topic.slug}`}
                  className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
                >
                  Ask the tutor about this topic
                </Link>
                <Link
                  href={`/quiz?topic=${detail.topic.slug}`}
                  className="rounded-md border border-cyan-700 px-4 py-2 text-sm font-semibold text-cyan-700 hover:bg-cyan-50 dark:text-cyan-400 dark:hover:bg-slate-800"
                >
                  Practise this topic
                </Link>
                {detail.topic.slug === "network-ports-protocols" && (
                  <Link
                    href="/quiz?topic=network-ports-protocols&difficulty=4,5"
                    className="rounded-md bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700 dark:bg-cyan-600 dark:hover:bg-cyan-500"
                  >
                    Advanced ports quiz (levels 4–5)
                  </Link>
                )}
              </div>
              {active.key_points.length > 0 && (
                <>
                  <h3 className="mt-5 text-base font-semibold">Key points</h3>
                  <ul className="mt-1 list-inside list-disc text-[15px] text-slate-700 dark:text-slate-300">
                    {active.key_points.map((k, i) => (
                      <li key={i}>{k}</li>
                    ))}
                  </ul>
                </>
              )}
            </>
          )}
        </article>
      </div>
    </div>
  );
}

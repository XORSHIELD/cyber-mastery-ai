"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import { ApiError, getTrackDetail, type TrackDetail } from "@/lib/api";

function MasteryBar({ value }: { value: number }) {
  return (
    <div
      className="h-2 w-28 overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700"
      role="img"
      aria-label={`${value}% mastery`}
    >
      <div className="h-full rounded-full bg-cyan-700" style={{ width: `${Math.min(100, value)}%` }} />
    </div>
  );
}

export default function TrackDetailPage({ params }: { params: { slug: string } }) {
  const { token, loading } = useAuth();
  const [detail, setDetail] = useState<TrackDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    getTrackDetail(token, params.slug)
      .then(setDetail)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load track."),
      );
  }, [token, params.slug]);

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Track progress</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to see per-topic mastery for this track.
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
  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Track not found</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
        <Link
          href="/tracks"
          className="mt-4 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          All tracks
        </Link>
      </div>
    );
  }
  if (!detail) {
    return <p className="text-slate-600 dark:text-slate-400">Loading track…</p>;
  }

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link
          href="/tracks"
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          ← All tracks
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">{detail.track.name}</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">{detail.track.description}</p>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Track mastery: {detail.mastery_avg}%
        </p>
        <div className="mt-3 flex flex-wrap gap-2">
          <Link
            href={`/quiz?track=${detail.track.slug}`}
            className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
          >
            Practise this track
          </Link>
          <Link
            href={`/quiz?track=${detail.track.slug}&mode=exam`}
            className="rounded-md border border-cyan-700 px-4 py-2 text-sm font-semibold text-cyan-700 hover:bg-cyan-50 dark:text-cyan-400 dark:hover:bg-slate-800"
          >
            Sit a mock exam
          </Link>
        </div>
      </div>
      <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-3 text-base font-semibold">Topics in this track</h2>
        <ul className="flex flex-col gap-2">
          {detail.topics.map((t) => (
            <li key={t.slug} className="flex items-center justify-between gap-3 text-sm">
              <Link
                href={`/topics/${t.slug}`}
                className="font-medium text-cyan-700 underline dark:text-cyan-400"
              >
                {t.title}
              </Link>
              <span className="flex items-center gap-2">
                <MasteryBar value={t.mastery} />
                <span className="w-12 text-right text-slate-500 dark:text-slate-400">
                  {t.mastery}%
                </span>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError, getTracks, type Track } from "@/lib/api";

export default function TracksPage() {
  const [tracks, setTracks] = useState<Track[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getTracks()
      .then(setTracks)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load tracks."),
      );
  }, []);

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load tracks</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
      </div>
    );
  }

  if (!tracks) {
    return <p className="text-slate-600 dark:text-slate-400">Loading tracks…</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Certification tracks</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Focused practice mapped to popular certifications. All practice
          questions are XORSHIELD originals — never official exam content.
        </p>
      </div>
      <ul className="grid gap-3 md:grid-cols-2">
        {tracks.map((t) => (
          <li
            key={t.slug}
            className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
          >
            <p className="text-xs font-semibold uppercase tracking-wide text-cyan-700 dark:text-cyan-400">
              {t.vendor}
            </p>
            <Link
              href={`/tracks/${t.slug}`}
              className="mt-1 block font-semibold text-cyan-700 underline dark:text-cyan-400"
            >
              {t.name}
            </Link>
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{t.description}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError, getProtocol, type Protocol } from "@/lib/api";

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <h2 className="mb-1 text-base font-semibold">{title}</h2>
      <div className="text-[15px] leading-relaxed text-slate-700 dark:text-slate-300">
        {children}
      </div>
    </section>
  );
}

export default function ProtocolDetailPage({ params }: { params: { port: string } }) {
  const [protocol, setProtocol] = useState<Protocol | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const port = Number(params.port);
    if (!Number.isInteger(port)) {
      setError("Invalid port number.");
      return;
    }
    getProtocol(port)
      .then(setProtocol)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load protocol."),
      );
  }, [params.port]);

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Protocol not found</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
        <Link
          href="/academy/protocols"
          className="mt-4 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          Back to library
        </Link>
      </div>
    );
  }

  if (!protocol) {
    return <p className="text-slate-600 dark:text-slate-400">Loading protocol…</p>;
  }

  const p = protocol;
  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link
          href="/academy/protocols"
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          ← Protocol library
        </Link>
        <h1 className="mt-1 flex flex-wrap items-center gap-2 text-2xl font-bold tracking-tight">
          <span className="rounded-md bg-slate-900 px-2 py-0.5 font-mono text-lg text-white">
            {p.port}
          </span>
          {p.service} — {p.full_name}
        </h1>
        <p className="mt-1 flex flex-wrap gap-2 text-sm text-slate-600 dark:text-slate-400">
          <span>{p.transport}</span>·<span>{p.category}</span>·
          <span className="font-semibold">{p.risk} risk when exposed</span>
        </p>
        <p className="mt-1 text-sm italic text-slate-500 dark:text-slate-400">{p.port_note}</p>
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Section title="Purpose">{p.purpose}</Section>
        <Section title="How communication works">{p.how_it_works}</Section>
        <Section title="Common applications">
          <ul className="list-inside list-disc">
            {p.apps.map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
        </Section>
        <Section title="Memory trick">{p.memory_trick}</Section>
        <Section title="Security implications">{p.security}</Section>
        <Section title="Common vulnerabilities">{p.vulns}</Section>
        <Section title="Identify it with Nmap">
          <code className="block overflow-x-auto rounded-md bg-slate-900 p-2 font-mono text-sm text-green-300">
            {p.nmap}
          </code>
        </Section>
        <Section title="Inspect it with Wireshark">{p.wireshark}</Section>
        <Section title="How to secure it">{p.hardening}</Section>
        <Section title="Real-world scenario">{p.scenario}</Section>
      </div>
      <div className="flex flex-wrap gap-2">
        <Link
          href="/quiz?topic=network-ports-protocols"
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          Practise ports quiz
        </Link>
        <Link
          href={`/tutor?topic=network-ports-protocols`}
          className="rounded-md border border-cyan-700 px-4 py-2 text-sm font-semibold text-cyan-700 hover:bg-cyan-50 dark:text-cyan-400 dark:hover:bg-slate-800"
        >
          Ask the tutor
        </Link>
        <Link
          href="/academy/flashcards"
          className="rounded-md border border-violet-700 px-4 py-2 text-sm font-semibold text-violet-700 hover:bg-violet-50 dark:text-violet-400 dark:hover:bg-slate-800"
        >
          Review flashcards
        </Link>
      </div>
    </div>
  );
}

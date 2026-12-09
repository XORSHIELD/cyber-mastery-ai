"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError, getProtocols, type Protocol } from "@/lib/api";

const RISK_CLS: Record<string, string> = {
  low: "bg-teal-100 text-teal-800 dark:bg-teal-900 dark:text-teal-200",
  medium: "bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-200",
  high: "bg-orange-200 text-orange-900 dark:bg-orange-900 dark:text-orange-200",
  critical: "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200",
};

export default function ProtocolsPage() {
  const [protocols, setProtocols] = useState<Protocol[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [risk, setRisk] = useState("");
  const [transport, setTransport] = useState("");

  useEffect(() => {
    getProtocols()
      .then(setProtocols)
      .catch((e: unknown) =>
        setError(e instanceof ApiError ? e.message : "Could not load protocols."),
      );
  }, []);

  if (error) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Could not load the library</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">{error}</p>
      </div>
    );
  }

  if (!protocols) {
    return <p className="text-slate-600 dark:text-slate-400">Loading protocol library…</p>;
  }

  const needle = q.trim().toLowerCase();
  const filtered = protocols.filter(
    (p) =>
      (!risk || p.risk === risk) &&
      (!transport || p.transport === transport) &&
      (!needle ||
        String(p.port).includes(needle) ||
        p.service.toLowerCase().includes(needle) ||
        p.full_name.toLowerCase().includes(needle)),
  );

  const selectCls =
    "rounded-md border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-600 dark:bg-slate-900";

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Link
          href="/academy"
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          ← Academy
        </Link>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">Protocol library</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {protocols.length} protocols documented — purpose, security, Nmap,
          Wireshark, hardening and memory tricks for each.
        </p>
      </div>
      <div className="flex flex-wrap gap-2">
        <input
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search port, service or name…"
          aria-label="Search protocols"
          className={`${selectCls} min-w-52 flex-1`}
        />
        <select
          value={transport}
          onChange={(e) => setTransport(e.target.value)}
          aria-label="Filter by transport"
          className={selectCls}
        >
          <option value="">All transports</option>
          <option value="TCP">TCP</option>
          <option value="UDP">UDP</option>
          <option value="TCP+UDP">TCP+UDP</option>
        </select>
        <select
          value={risk}
          onChange={(e) => setRisk(e.target.value)}
          aria-label="Filter by risk"
          className={selectCls}
        >
          <option value="">All risk levels</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>
        </select>
      </div>
      {filtered.length === 0 ? (
        <p className="text-sm text-slate-600 dark:text-slate-400">
          No protocols match those filters.
        </p>
      ) : (
        <ul className="grid gap-3 md:grid-cols-2">
          {filtered.map((p) => (
            <li
              key={p.port}
              className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
            >
              <div className="flex items-center gap-2">
                <span className="rounded-md bg-slate-900 px-2 py-0.5 font-mono text-sm font-bold text-white">
                  {p.port}
                </span>
                <Link
                  href={`/academy/protocols/${p.port}`}
                  className="font-semibold text-cyan-700 underline dark:text-cyan-400"
                >
                  {p.service} — {p.full_name}
                </Link>
              </div>
              <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{p.purpose}</p>
              <p className="mt-2 flex flex-wrap gap-2 text-xs">
                <span className="rounded-full bg-slate-100 px-2 py-0.5 font-medium dark:bg-slate-800">
                  {p.transport}
                </span>
                <span className="rounded-full bg-slate-100 px-2 py-0.5 font-medium dark:bg-slate-800">
                  {p.category}
                </span>
                <span
                  className={`rounded-full px-2 py-0.5 font-medium ${RISK_CLS[p.risk] ?? ""}`}
                >
                  {p.risk} risk
                </span>
              </p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

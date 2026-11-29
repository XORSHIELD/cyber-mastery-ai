"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  adminActivity,
  adminDeleteLesson,
  adminDeleteQuestion,
  adminDeleteTopic,
  adminDeleteTrack,
  adminDraftQuestions,
  adminPatchSettings,
  adminPatchUser,
  adminQuestions,
  adminSaveLesson,
  adminSaveQuestion,
  adminSaveTrack,
  adminSettings,
  adminStats,
  adminUsers,
  adminCreateTopic,
  getTopic,
  getTopics,
  getTracks,
  type AdminActivity,
  type AdminSettings,
  type AdminStats,
  type AdminUser,
  type QuizQuestion,
  type Topic,
  type Track,
} from "@/lib/api";

type Tab = "overview" | "users" | "questions" | "content" | "settings" | "activity";

const TABS: { key: Tab; label: string }[] = [
  { key: "overview", label: "Overview" },
  { key: "users", label: "Users" },
  { key: "questions", label: "Questions" },
  { key: "content", label: "Topics · Lessons · Tracks" },
  { key: "settings", label: "AI settings" },
  { key: "activity", label: "Activity" },
];

const btn =
  "rounded-md bg-cyan-700 px-3 py-1.5 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50";
const btnGhost =
  "rounded-md border border-slate-300 px-3 py-1.5 text-sm font-medium hover:bg-slate-100 dark:border-slate-600 dark:hover:bg-slate-800";
const inputCls =
  "rounded-md border border-slate-300 bg-white px-2 py-1.5 text-sm dark:border-slate-600 dark:bg-slate-900";

function JsonEditor({
  initial,
  onSave,
  busy,
}: {
  initial: string;
  onSave: (body: object) => Promise<void>;
  busy: boolean;
}) {
  const [text, setText] = useState(initial);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => setText(initial), [initial]);
  const save = async () => {
    setError(null);
    let body: object;
    try {
      body = JSON.parse(text) as object;
    } catch {
      setError("Invalid JSON.");
      return;
    }
    await onSave(body);
  };
  return (
    <div className="flex flex-col gap-2">
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={8}
        spellCheck={false}
        className="w-full rounded-md border border-slate-300 bg-white p-2 font-mono text-xs dark:border-slate-600 dark:bg-slate-900"
      />
      {error && <p className="text-sm text-red-600">{error}</p>}
      <div>
        <button type="button" onClick={() => void save()} disabled={busy} className={btn}>
          {busy ? "Saving…" : "Save"}
        </button>
      </div>
    </div>
  );
}

function OverviewTab({ token }: { token: string }) {
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    adminStats(token)
      .then(setStats)
      .catch((e: unknown) => setError(e instanceof ApiError ? e.message : "Failed to load."));
  }, [token]);
  if (error) return <p className="text-sm text-red-600">{error}</p>;
  if (!stats) return <p className="text-sm text-slate-500">Loading…</p>;
  return (
    <div className="flex flex-col gap-4">
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {[
          ["Users", stats.users],
          ["Attempts", stats.attempts],
          ["Answers", stats.answers],
          ["Questions", stats.questions],
        ].map(([label, v]) => (
          <div
            key={label as string}
            className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
          >
            <p className="text-sm text-slate-500">{label}</p>
            <p className="text-2xl font-bold">{v}</p>
          </div>
        ))}
      </div>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h3 className="mb-2 text-sm font-semibold">Recent activity log</h3>
        <ul className="flex max-h-64 flex-col gap-1 overflow-y-auto text-sm">
          {stats.recent_audit.map((a) => (
            <li key={a.id} className="text-slate-600 dark:text-slate-400">
              <span className="font-mono text-xs">{a.created_at}</span> — {a.action}{" "}
              {a.detail}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

function UsersTab({ token }: { token: string }) {
  const [users, setUsers] = useState<AdminUser[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const load = () =>
    adminUsers(token)
      .then(setUsers)
      .catch((e: unknown) => setError(e instanceof ApiError ? e.message : "Failed to load."));
  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);
  const saveRole = async (u: AdminUser, role: string) => {
    setError(null);
    try {
      await adminPatchUser(token, u.id, { role });
      await load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Update failed.");
    }
  };
  if (error) return <p className="text-sm text-red-600">{error}</p>;
  if (!users) return <p className="text-sm text-slate-500">Loading…</p>;
  return (
    <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-slate-200 dark:border-slate-700">
            <th className="py-2 pr-3">Email</th>
            <th className="py-2 pr-3">Name</th>
            <th className="py-2 pr-3">Role</th>
            <th className="py-2 pr-3">Level</th>
            <th className="py-2">XP</th>
          </tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id} className="border-b border-slate-100 last:border-0 dark:border-slate-800">
              <td className="py-2 pr-3">{u.email}</td>
              <td className="py-2 pr-3">{u.display_name}</td>
              <td className="py-2 pr-3">
                <select
                  value={u.role}
                  onChange={(e) => void saveRole(u, e.target.value)}
                  className={inputCls}
                  aria-label={`Role for ${u.email}`}
                >
                  <option value="learner">learner</option>
                  <option value="admin">admin</option>
                </select>
              </td>
              <td className="py-2 pr-3">{u.level}</td>
              <td className="py-2">{u.xp}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const QUESTION_TEMPLATE = `{
  "topic_slug": "tcp-udp",
  "qtype": "mcq",
  "difficulty": 1,
  "prompt": "",
  "options": ["A", "B", "C", "D"],
  "answer_key": {"index": 0},
  "rubric": null,
  "explanation": "",
  "validated": 0
}`;

function QuestionsTab({ token }: { token: string }) {
  const [topic, setTopic] = useState("");
  const [validated, setValidated] = useState("0");
  const [rows, setRows] = useState<(QuizQuestion & { validated: number })[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState<{ id: number | null; json: string } | null>(null);

  const load = async () => {
    setError(null);
    try {
      const data = (await adminQuestions(
        token,
        topic.trim() || undefined,
        validated || undefined,
      )) as (QuizQuestion & { validated: number })[];
      setRows(data);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Failed to load.");
    }
  };
  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const remove = async (id: number) => {
    if (!window.confirm(`Delete question ${id}?`)) return;
    setBusy(true);
    try {
      await adminDeleteQuestion(token, id);
      await load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Delete failed.");
    } finally {
      setBusy(false);
    }
  };

  const save = async (id: number | null, body: object) => {
    setBusy(true);
    setError(null);
    try {
      await adminSaveQuestion(token, id, body);
      setEditing(null);
      await load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Save failed.");
    } finally {
      setBusy(false);
    }
  };

  const draft = async () => {
    setBusy(true);
    setError(null);
    try {
      const out = await adminDraftQuestions(token, {
        topic_slug: topic.trim() || "tcp-udp",
        qtype: "mcq",
        difficulty: 2,
        count: 3,
      });
      if (out.drafts.length === 0) {
        setError(out.warnings.join(" ") || "No usable drafts returned.");
        return;
      }
      setEditing({
        id: null,
        json: JSON.stringify(
          { topic_slug: out.topic_slug, validated: 0, ...out.drafts[0] },
          null,
          2,
        ),
      });
      if (out.warnings.length > 0) {
        setError(`Draft 1 of ${out.drafts.length} loaded. ${out.warnings.join(" ")}`);
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Drafting failed.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-end gap-2">
        <label className="text-sm">
          Topic slug{" "}
          <input
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="tcp-udp"
            className={inputCls}
          />
        </label>
        <label className="text-sm">
          Validated{" "}
          <select value={validated} onChange={(e) => setValidated(e.target.value)} className={inputCls}>
            <option value="">all</option>
            <option value="1">yes</option>
            <option value="0">no (review queue)</option>
          </select>
        </label>
        <button type="button" onClick={() => void load()} className={btnGhost}>
          Load
        </button>
        <button
          type="button"
          onClick={() => setEditing({ id: null, json: QUESTION_TEMPLATE })}
          className={btnGhost}
        >
          New question
        </button>
        <button
          type="button"
          onClick={() => void draft()}
          disabled={busy}
          title="Draft with the AI provider (needs API key)"
          className={btnGhost}
        >
          AI draft
        </button>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {editing && (
        <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h3 className="mb-2 text-sm font-semibold">
            {editing.id === null ? "New question (JSON)" : `Edit question ${editing.id} (JSON)`}
          </h3>
          <JsonEditor initial={editing.json} busy={busy} onSave={(b) => save(editing.id, b)} />
          <button type="button" onClick={() => setEditing(null)} className={`${btnGhost} mt-2`}>
            Cancel
          </button>
        </div>
      )}
      {rows === null ? (
        <p className="text-sm text-slate-500">Loading…</p>
      ) : (
        <ul className="flex flex-col gap-2">
          {rows.slice(0, 100).map((q) => (
            <li
              key={q.id}
              className="flex items-center justify-between gap-2 rounded-lg border border-slate-200 bg-white p-3 text-sm dark:border-slate-700 dark:bg-slate-900"
            >
              <span className="min-w-0">
                <span className="font-mono text-xs text-slate-500">#{q.id} </span>
                {q.prompt.slice(0, 90)}
                <span className="ml-2 text-xs text-slate-500">
                  {q.qtype} · L{q.difficulty} · {q.validated ? "live" : "draft"}
                </span>
              </span>
              <span className="flex shrink-0 gap-1">
                {!q.validated && (
                  <button
                    type="button"
                    onClick={() => void save(q.id, { validated: 1 })}
                    className={btn}
                  >
                    Approve
                  </button>
                )}
                <button
                  type="button"
                  onClick={() =>
                    setEditing({
                      id: q.id,
                      json: JSON.stringify(
                        {
                          prompt: q.prompt,
                          difficulty: q.difficulty,
                          options: q.options,
                          explanation: "",
                          validated: q.validated,
                        },
                        null,
                        2,
                      ),
                    })
                  }
                  className={btnGhost}
                >
                  Edit
                </button>
                <button type="button" onClick={() => void remove(q.id)} className={btnGhost}>
                  Delete
                </button>
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function ContentTab({ token }: { token: string }) {
  const [topics, setTopics] = useState<Topic[] | null>(null);
  const [tracks, setTracks] = useState<Track[] | null>(null);
  const [slug, setSlug] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState<{ kind: string; label: string; json: string } | null>(
    null,
  );

  const load = async () => {
    try {
      const [t, r] = await Promise.all([getTopics(), getTracks()]);
      setTopics(t);
      setTracks(r);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Failed to load.");
    }
  };
  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const act = async (fn: () => Promise<unknown>, done?: () => void) => {
    setBusy(true);
    setError(null);
    try {
      await fn();
      setEditing(null);
      done?.();
      await load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Action failed.");
    } finally {
      setBusy(false);
    }
  };

  const lessonsFor = async (topicSlug: string) => {
    const d = await getTopic(topicSlug);
    return d.lessons;
  };
  const [lessonTopic, setLessonTopic] = useState("");
  const [lessons, setLessons] = useState<{ id: number; title: string }[] | null>(null);
  const showLessons = async () => {
    setError(null);
    try {
      const ls = await lessonsFor(lessonTopic.trim());
      setLessons(ls.map((l) => ({ id: l.id, title: l.title })));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Unknown topic.");
    }
  };

  return (
    <div className="flex flex-col gap-6">
      {error && <p className="text-sm text-red-600">{error}</p>}
      <section>
        <h3 className="mb-2 text-sm font-semibold">Topics ({topics?.length ?? "…"})</h3>
        <div className="flex flex-wrap items-end gap-2">
          <label className="text-sm">
            Slug{" "}
            <input value={slug} onChange={(e) => setSlug(e.target.value)} className={inputCls} />
          </label>
          <button
            type="button"
            onClick={() =>
              setEditing({
                kind: "topic",
                label: "New topic (JSON)",
                json: JSON.stringify(
                  { slug: slug || "new-topic", title: "", category: "", description: "" },
                  null,
                  2,
                ),
              })
            }
            className={btnGhost}
          >
            New topic
          </button>
          <button
            type="button"
            disabled={!slug.trim()}
            onClick={() => {
              if (!window.confirm(`Delete topic ${slug}? Must be empty first.`)) return;
              void act(() => adminDeleteTopic(token, slug.trim()));
            }}
            className={btnGhost}
          >
            Delete topic
          </button>
        </div>
      </section>
      <section>
        <h3 className="mb-2 text-sm font-semibold">Lessons</h3>
        <div className="flex flex-wrap items-end gap-2">
          <label className="text-sm">
            Topic slug{" "}
            <input
              value={lessonTopic}
              onChange={(e) => setLessonTopic(e.target.value)}
              className={inputCls}
            />
          </label>
          <button type="button" onClick={() => void showLessons()} className={btnGhost}>
            List lessons
          </button>
          <button
            type="button"
            onClick={() =>
              setEditing({
                kind: "lesson",
                label: "New lesson (JSON)",
                json: JSON.stringify(
                  {
                    topic_slug: lessonTopic.trim() || "tcp-udp",
                    title: "",
                    body_md: "",
                    key_points: [],
                    level: "beginner",
                  },
                  null,
                  2,
                ),
              })
            }
            className={btnGhost}
          >
            New lesson
          </button>
        </div>
        {lessons && (
          <ul className="mt-2 flex flex-col gap-1 text-sm">
            {lessons.map((l) => (
              <li key={l.id} className="flex items-center justify-between gap-2">
                <span>
                  <span className="font-mono text-xs text-slate-500">#{l.id} </span>
                  {l.title}
                </span>
                <button
                  type="button"
                  onClick={() => {
                    if (!window.confirm(`Delete lesson ${l.id}?`)) return;
                    void act(async () => {
                      await adminDeleteLesson(token, l.id);
                    });
                  }}
                  className={btnGhost}
                >
                  Delete
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
      <section>
        <h3 className="mb-2 text-sm font-semibold">Tracks ({tracks?.length ?? "…"})</h3>
        <ul className="flex flex-col gap-1 text-sm">
          {(tracks ?? []).map((t) => (
            <li key={t.slug} className="flex items-center justify-between gap-2">
              <span>
                <span className="font-mono text-xs text-slate-500">{t.slug} </span>
                {t.name}
              </span>
              <span className="flex gap-1">
                <button
                  type="button"
                  onClick={() =>
                    setEditing({
                      kind: `track:${t.slug}`,
                      label: `Edit track ${t.slug} (JSON)`,
                      json: JSON.stringify(
                        {
                          name: t.name,
                          vendor: t.vendor,
                          description: t.description,
                        },
                        null,
                        2,
                      ),
                    })
                  }
                  className={btnGhost}
                >
                  Edit
                </button>
                <button
                  type="button"
                  onClick={() => {
                    if (!window.confirm(`Delete track ${t.slug}?`)) return;
                    void act(() => adminDeleteTrack(token, t.slug));
                  }}
                  className={btnGhost}
                >
                  Delete
                </button>
              </span>
            </li>
          ))}
        </ul>
        <button
          type="button"
          onClick={() =>
            setEditing({
              kind: "track",
              label: "New track (JSON)",
              json: JSON.stringify(
                { slug: "new-track", name: "", vendor: "", topic_slugs: [], description: "" },
                null,
                2,
              ),
            })
          }
          className={`${btnGhost} mt-2`}
        >
          New track
        </button>
      </section>
      {editing && (
        <div className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h3 className="mb-2 text-sm font-semibold">{editing.label}</h3>
          <JsonEditor
            initial={editing.json}
            busy={busy}
            onSave={(b) => {
              const body = b as Record<string, unknown>;
              if (editing.kind === "topic")
                return act(() => adminCreateTopic(token, body));
              if (editing.kind === "lesson")
                return act(() => adminSaveLesson(token, null, body));
              if (editing.kind === "track")
                return act(() => adminSaveTrack(token, null, body));
              const slugPart = editing.kind.split(":")[1];
              return act(() => adminSaveTrack(token, slugPart, body));
            }}
          />
          <button type="button" onClick={() => setEditing(null)} className={`${btnGhost} mt-2`}>
            Cancel
          </button>
        </div>
      )}
    </div>
  );
}

function SettingsTab({ token }: { token: string }) {
  const [settings, setSettings] = useState<AdminSettings | null>(null);
  const [error, setError] = useState<string | null>(null);
  const load = () =>
    adminSettings(token)
      .then(setSettings)
      .catch((e: unknown) => setError(e instanceof ApiError ? e.message : "Failed to load."));
  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);
  const toggle = async (on: boolean) => {
    setError(null);
    try {
      await adminPatchSettings(token, { ai_enabled: on });
      await load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Save failed.");
    }
  };
  if (error) return <p className="text-sm text-red-600">{error}</p>;
  if (!settings) return <p className="text-sm text-slate-500">Loading…</p>;
  return (
    <div className="flex max-w-xl flex-col gap-3 rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
      <label className="flex cursor-pointer items-center gap-2 text-sm font-medium">
        <input
          type="checkbox"
          checked={settings.ai_enabled}
          onChange={(e) => void toggle(e.target.checked)}
          className="accent-cyan-700"
        />
        Live AI provider enabled (kill switch)
      </label>
      <p className="text-sm text-slate-600 dark:text-slate-400">
        OpenAI configured: {settings.openai_configured ? "yes" : "no"} · model:{" "}
        {settings.openai_model || "—"}
      </p>
      <p className="text-sm text-slate-500 dark:text-slate-400">
        When off, tutoring and grading assistance fall back to the offline engine.
      </p>
    </div>
  );
}

function ActivityTab({ token }: { token: string }) {
  const [act, setAct] = useState<AdminActivity | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    adminActivity(token)
      .then(setAct)
      .catch((e: unknown) => setError(e instanceof ApiError ? e.message : "Failed to load."));
  }, [token]);
  if (error) return <p className="text-sm text-red-600">{error}</p>;
  if (!act) return <p className="text-sm text-slate-500">Loading…</p>;
  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-slate-500 dark:text-slate-400">
        Per-worker counters since boot ({act.since_boot_seconds}s ago).
      </p>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h3 className="mb-2 text-sm font-semibold">Requests by endpoint</h3>
        <ul className="flex max-h-64 flex-col gap-1 overflow-y-auto font-mono text-xs">
          {act.paths.map((p) => (
            <li key={p.path} className="flex justify-between gap-2">
              <span className="truncate">{p.path}</span>
              <span>
                {p.total} total{p.errors > 0 && ` · ${p.errors} errors`}
              </span>
            </li>
          ))}
        </ul>
      </section>
      <section className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h3 className="mb-2 text-sm font-semibold">Recent errors</h3>
        {act.recent_errors.length === 0 ? (
          <p className="text-sm text-slate-500">None recorded.</p>
        ) : (
          <ul className="flex max-h-48 flex-col gap-1 overflow-y-auto font-mono text-xs">
            {act.recent_errors.map((e, i) => (
              <li key={i}>
                {e.status} {e.path}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}

export default function AdminPage() {
  const { token, user, loading } = useAuth();
  const [tab, setTab] = useState<Tab>("overview");

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token || !user) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Administration</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">Sign in to continue.</p>
        <Link
          href="/login"
          className="mt-4 inline-block rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
        >
          Sign in
        </Link>
      </div>
    );
  }
  if (user.role !== "admin") {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Admins only</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          This area requires an administrator account.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold tracking-tight">Administration</h1>
      <div className="flex flex-wrap gap-1" role="tablist" aria-label="Admin sections">
        {TABS.map((t) => (
          <button
            key={t.key}
            type="button"
            role="tab"
            aria-selected={tab === t.key}
            onClick={() => setTab(t.key)}
            className={
              tab === t.key
                ? "rounded-md bg-cyan-700 px-3 py-1.5 text-sm font-semibold text-white"
                : "rounded-md px-3 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
            }
          >
            {t.label}
          </button>
        ))}
      </div>
      {tab === "overview" && <OverviewTab token={token} />}
      {tab === "users" && <UsersTab token={token} />}
      {tab === "questions" && <QuestionsTab token={token} />}
      {tab === "content" && <ContentTab token={token} />}
      {tab === "settings" && <SettingsTab token={token} />}
      {tab === "activity" && <ActivityTab token={token} />}
    </div>
  );
}

"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import Markdown from "@/components/Markdown";
import MicButton from "@/components/MicButton";
import SpeakButton from "@/components/SpeakButton";
import { speak, startListening, stopSpeaking, sttSupported, ttsSupported } from "@/lib/voice";
import { useAuth } from "@/lib/auth";
import {
  ApiError,
  chatTutor,
  saveTranscript,
  submitAttempt,
  type CheckQuestion,
  type GradedAnswer,
} from "@/lib/api";

interface Message {
  id: number;
  role: "user" | "tutor";
  text: string;
  provider?: string;
  check?: CheckQuestion | null;
}

function ProviderBadge({ provider }: { provider: string }) {
  const style =
    provider === "openai"
      ? "bg-teal-100 text-teal-800 dark:bg-teal-900 dark:text-teal-200"
      : provider === "guard"
        ? "bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-200"
        : "bg-slate-200 text-slate-700 dark:bg-slate-700 dark:text-slate-200";
  const label =
    provider === "openai" ? "live AI" : provider === "guard" ? "exam guard" : "offline tutor";
  return (
    <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${style}`}>
      {label}
    </span>
  );
}

function CheckCard({ token, check }: { token: string; check: CheckQuestion }) {
  const [response, setResponse] = useState("");
  const [result, setResult] = useState<GradedAnswer | null>(null);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const choices = check.qtype === "tf" ? ["True", "False"] : check.options;

  const submit = async () => {
    if (!response.trim() || sending) return;
    setSending(true);
    setError(null);
    try {
      const report = await submitAttempt(token, {
        mode: "practice",
        topic_slug: check.topic_slug,
        answers: [{ question_id: check.id, response: response.trim() }],
      });
      setResult(report.answers[0] ?? null);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not submit answer.");
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="mt-3 rounded-lg border border-cyan-700/40 bg-cyan-50 p-4 dark:border-cyan-500/40 dark:bg-slate-800">
      <p className="text-sm font-semibold text-cyan-900 dark:text-cyan-200">
        Check yourself
      </p>
      <p className="mt-1 text-[15px]">{check.prompt}</p>
      {choices ? (
        <div className="mt-2 flex flex-col gap-1.5">
          {choices.map((c) => (
            <label
              key={c}
              className="flex cursor-pointer items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-1.5 text-sm dark:border-slate-600 dark:bg-slate-900"
            >
              <input
                type="radio"
                name={`check-${check.id}`}
                value={c}
                checked={response === c}
                onChange={() => setResponse(c)}
                className="accent-cyan-700"
              />
              {c}
            </label>
          ))}
        </div>
      ) : (
        <>
          <textarea
            value={response}
            onChange={(e) => setResponse(e.target.value)}
            rows={3}
            placeholder="Type your answer in your own words…"
            className="mt-2 w-full rounded-md border border-slate-300 bg-white p-2 text-sm dark:border-slate-600 dark:bg-slate-900"
          />
          <div className="mt-2">
            <MicButton onText={setResponse} onError={setError} />
          </div>
        </>
      )}
      <button
        type="button"
        onClick={() => void submit()}
        disabled={sending || !response.trim()}
        className="mt-2 rounded-md bg-cyan-700 px-4 py-1.5 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
      >
        {sending ? "Checking…" : result ? "Try again" : "Check answer"}
      </button>
      {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
      {result && (
        <div className="mt-2 rounded-md bg-white p-3 text-sm dark:bg-slate-900">
          <p className={result.correct ? "font-semibold text-teal-700 dark:text-teal-400" : "font-semibold text-amber-700 dark:text-amber-400"}>
            {result.correct
              ? `Correct — ${result.points}/${result.max_points} points.`
              : `Not quite — ${result.points}/${result.max_points} points.`}
          </p>
          <p className="mt-1 text-slate-700 dark:text-slate-300">{result.feedback}</p>
          {result.explanation && (
            <p className="mt-1 text-slate-600 dark:text-slate-400">{result.explanation}</p>
          )}
          {!result.correct && result.correct_answer && (
            <p className="mt-1 text-slate-600 dark:text-slate-400">
              Expected answer: {result.correct_answer}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

const TOPIC_CHIPS = ["Explain simply", "Go deeper", "Give an example", "Ask me a question"];
const GENERAL_CHIPS = [
  "Teach me TCP vs UDP",
  "Explain DNS simply",
  "Teach me the CIA triad",
  "Quiz me on Linux permissions",
];

function TutorChat({ token, topicSlug }: { token: string; topicSlug: string | null }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [rate, setRate] = useState(1);
  const [voiceMode, setVoiceMode] = useState(false);
  const [voiceSupported, setVoiceSupported] = useState(false);
  const [autoState, setAutoState] = useState<"idle" | "speaking" | "listening">("idle");
  const bottomRef = useRef<HTMLDivElement>(null);
  const idRef = useRef(0);
  const voiceStopRef = useRef<(() => void) | null>(null);
  const spokenRef = useRef<number | null>(null);
  const voiceModeRef = useRef(false);
  voiceModeRef.current = voiceMode;

  useEffect(() => {
    setVoiceSupported(sttSupported() && ttsSupported());
    return () => {
      voiceStopRef.current?.();
      stopSpeaking();
    };
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = async (text: string) => {
    const message = text.trim();
    if (!message || sending) return;
    const history = messages
      .slice(-8)
      .map((m) => ({
        role: m.role === "user" ? "user" : "assistant",
        content: m.text.slice(0, 1500),
      }));
    idRef.current += 1;
    setMessages((ms) => [...ms, { id: idRef.current, role: "user", text: message }]);
    setInput("");
    setSending(true);
    setError(null);
    try {
      const reply = await chatTutor(token, message, topicSlug ?? undefined, history);
      idRef.current += 1;
      setMessages((ms) => [
        ...ms,
        {
          id: idRef.current,
          role: "tutor",
          text: reply.reply_md,
          provider: reply.provider,
          check: reply.check_question,
        },
      ]);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not reach the tutor.");
    } finally {
      setSending(false);
    }
  };

  const sendRef = useRef(send);
  sendRef.current = send;

  const stopVoiceLoop = () => {
    voiceStopRef.current?.();
    voiceStopRef.current = null;
    stopSpeaking();
    setAutoState("idle");
  };

  const toggleVoice = () => {
    if (voiceMode) {
      setVoiceMode(false);
      stopVoiceLoop();
    } else {
      spokenRef.current = null;
      setError(null);
      setVoiceMode(true);
    }
  };

  useEffect(() => {
    if (!voiceMode) return;
    const last = messages[messages.length - 1];
    if (!last || last.role !== "tutor" || sending) return;
    if (spokenRef.current === last.id) return;
    spokenRef.current = last.id;
    setAutoState("speaking");
    speak(last.text, rate, () => {
      if (!voiceModeRef.current) {
        setAutoState("idle");
        return;
      }
      setAutoState("listening");
      voiceStopRef.current = startListening(
        (text) => {
          setAutoState("idle");
          void sendRef.current(text);
        },
        (message) => {
          setError(message);
          setVoiceMode(false);
          setAutoState("idle");
        },
      );
    });
  }, [messages, voiceMode, sending, rate]);

  const chips = topicSlug ? TOPIC_CHIPS : GENERAL_CHIPS;

  return (
    <div className="flex flex-col gap-4">
      {voiceSupported && (
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={toggleVoice}
            aria-pressed={voiceMode}
            className={
              voiceMode
                ? "rounded-md bg-red-600 px-4 py-2 text-sm font-semibold text-white hover:bg-red-700"
                : "rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800"
            }
          >
            {voiceMode ? "Stop voice conversation" : "Start voice conversation"}
          </button>
          {voiceMode && (
            <span className="text-sm text-slate-600 dark:text-slate-400" aria-live="polite">
              {autoState === "speaking"
                ? "Speaking — your turn next…"
                : autoState === "listening"
                  ? "Listening — speak now."
                  : sending
                    ? "Thinking…"
                    : "Voice mode on — send a message to begin."}
            </span>
          )}
        </div>
      )}
      <div className="flex flex-col gap-3">
        {messages.length === 0 && (
          <p className="text-slate-600 dark:text-slate-400">
            Ask anything — try a suggestion below, or type your own question.
          </p>
        )}
        {messages.map((m) =>
          m.role === "user" ? (
            <div key={m.id} className="flex justify-end">
              <p className="max-w-[85%] rounded-lg bg-cyan-700 px-4 py-2 text-[15px] text-white">
                {m.text}
              </p>
            </div>
          ) : (
            <div
              key={m.id}
              className="rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-900"
            >
              <div className="mb-1 flex items-center justify-between gap-2">
                <ProviderBadge provider={m.provider ?? "offline"} />
                <SpeakButton text={m.text} rate={rate} />
              </div>
              <div className="text-[15px] leading-relaxed text-slate-800 dark:text-slate-200">
                <Markdown text={m.text} />
              </div>
              {m.check && <CheckCard token={token} check={m.check} />}
            </div>
          ),
        )}
        {sending && (
          <p className="text-sm text-slate-500 dark:text-slate-400">Tutor is thinking…</p>
        )}
        <div ref={bottomRef} />
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      <div className="flex flex-wrap gap-2">
        {chips.map((c) => (
          <button
            key={c}
            type="button"
            onClick={() => void send(c)}
            disabled={sending}
            className="rounded-full border border-slate-300 px-3 py-1 text-sm text-slate-700 hover:bg-slate-100 disabled:opacity-50 dark:border-slate-600 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            {c}
          </button>
        ))}
      </div>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void send(input);
        }}
        className="flex flex-wrap items-center gap-2"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={topicSlug ? `Ask about ${topicSlug}…` : "Ask a cybersecurity question…"}
          aria-label="Message the tutor"
          className="min-w-0 flex-1 rounded-md border border-slate-300 bg-white px-3 py-2 text-[15px] dark:border-slate-600 dark:bg-slate-900"
        />
        <MicButton
          onText={(t) => {
            setInput(t);
            saveTranscript(token, { kind: "question", text: t }).catch(() => {});
          }}
          onError={setError}
        />
        <select
          value={rate}
          onChange={(e) => setRate(Number(e.target.value))}
          aria-label="Voice playback speed"
          title="Voice playback speed"
          className="rounded-md border border-slate-300 bg-white px-2 py-2 text-sm dark:border-slate-600 dark:bg-slate-900"
        >
          <option value={0.9}>0.9×</option>
          <option value={1}>1×</option>
          <option value={1.15}>1.15×</option>
          <option value={1.3}>1.3×</option>
        </select>
        <button
          type="submit"
          disabled={sending || !input.trim()}
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}

function TutorPageInner() {
  const params = useSearchParams();
  const topic = params.get("topic");
  const { token, loading } = useAuth();

  if (loading) {
    return <p className="text-slate-600 dark:text-slate-400">Loading…</p>;
  }
  if (!token) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-900">
        <h1 className="text-xl font-bold">AI tutor</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-400">
          Sign in to chat with your personal cybersecurity instructor.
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
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">AI tutor</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          {topic ? (
            <>
              Focused on <span className="font-mono text-sm">{topic}</span>.{" "}
              <Link href="/tutor" className="font-medium text-cyan-700 underline dark:text-cyan-400">
                Clear topic
              </Link>
            </>
          ) : (
            "Ask anything, from first principles to expert depth."
          )}
        </p>
      </div>
      <TutorChat token={token} topicSlug={topic} />
    </div>
  );
}

export default function TutorPage() {
  return (
    <Suspense fallback={<p className="text-slate-600 dark:text-slate-400">Loading tutor…</p>}>
      <TutorPageInner />
    </Suspense>
  );
}

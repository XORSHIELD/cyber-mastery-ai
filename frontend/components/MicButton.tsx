"use client";

import { useEffect, useRef, useState } from "react";
import { startListening, sttSupported } from "@/lib/voice";

function MicIcon({ active }: { active: boolean }) {
  return (
    <svg
      width="16"
      height="16"
      viewBox="0 0 16 16"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={active ? "animate-pulse" : undefined}
    >
      <rect x="6" y="1" width="4" height="7" rx="2" />
      <path d="M3.5 7a4.5 4.5 0 0 0 9 0M8 11.5V14" />
    </svg>
  );
}

function StopIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" fill="currentColor" aria-hidden="true">
      <rect x="2.5" y="2.5" width="9" height="9" rx="1.5" />
    </svg>
  );
}

/** Microphone button: hidden where recognition is unsupported. */
export default function MicButton({
  onText,
  onError,
  label = "Dictate",
}: {
  onText: (text: string) => void;
  onError: (message: string) => void;
  label?: string;
}) {
  const [listening, setListening] = useState(false);
  const [supported, setSupported] = useState(false);
  const stopRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    setSupported(sttSupported());
    return () => stopRef.current?.();
  }, []);

  if (!supported) return null;

  const toggle = () => {
    if (listening) {
      stopRef.current?.();
      setListening(false);
      return;
    }
    setListening(true);
    stopRef.current = startListening(
      (text) => {
        setListening(false);
        onText(text);
      },
      (message) => {
        setListening(false);
        onError(message);
      },
    );
  };

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={listening ? "Stop listening" : "Start voice input"}
      title={listening ? "Stop listening" : "Speak instead of typing"}
      className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-2 text-sm font-medium ${
        listening
          ? "border-red-500 bg-red-50 text-red-700 dark:bg-red-950 dark:text-red-300"
          : "border-slate-300 text-slate-700 hover:bg-slate-100 dark:border-slate-600 dark:text-slate-200 dark:hover:bg-slate-800"
      }`}
    >
      {listening ? <StopIcon /> : <MicIcon active={false} />}
      {listening ? "Listening…" : label}
    </button>
  );
}

"use client";

import { useEffect, useState } from "react";
import { speak, stopSpeaking, ttsSupported } from "@/lib/voice";

function SpeakerIcon() {
  return (
    <svg
      width="14"
      height="14"
      viewBox="0 0 14 14"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M2 5.5v3h2.5L8 11V3L4.5 5.5H2Z" />
      <path d="M10 5.5a2.5 2.5 0 0 1 0 3M11.5 4a4.5 4.5 0 0 1 0 6" />
    </svg>
  );
}

function StopIcon() {
  return (
    <svg width="12" height="12" viewBox="0 0 14 14" fill="currentColor" aria-hidden="true">
      <rect x="2.5" y="2.5" width="9" height="9" rx="1.5" />
    </svg>
  );
}

/** Play/stop button for reading text aloud. */
export default function SpeakButton({
  text,
  rate = 1,
  label = "Listen",
}: {
  text: string;
  rate?: number;
  label?: string;
}) {
  const [speaking, setSpeaking] = useState(false);
  const [supported, setSupported] = useState(false);

  useEffect(() => {
    setSupported(ttsSupported());
    return () => stopSpeaking();
  }, []);

  if (!supported || !text.trim()) return null;

  const toggle = () => {
    if (speaking) {
      stopSpeaking();
      setSpeaking(false);
      return;
    }
    speak(text, rate, () => setSpeaking(false));
    setSpeaking(true);
  };

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={speaking ? "Stop playback" : "Read aloud"}
      className="inline-flex items-center gap-1 rounded-md border border-slate-300 px-2 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-800"
    >
      {speaking ? <StopIcon /> : <SpeakerIcon />}
      {speaking ? "Stop" : label}
    </button>
  );
}

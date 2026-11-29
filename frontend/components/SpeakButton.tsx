"use client";

import { useEffect, useState } from "react";
import { speak, stopSpeaking, ttsSupported } from "@/lib/voice";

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
      className="rounded-md border border-slate-300 px-2 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-800"
    >
      {speaking ? "⏹ Stop" : `🔊 ${label}`}
    </button>
  );
}

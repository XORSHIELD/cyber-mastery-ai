"use client";

import { useEffect, useRef, useState } from "react";
import { startListening, sttSupported } from "@/lib/voice";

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
      className={`rounded-md border px-3 py-2 text-sm font-medium ${
        listening
          ? "animate-pulse border-red-500 bg-red-50 text-red-700 dark:bg-red-950 dark:text-red-300"
          : "border-slate-300 text-slate-700 hover:bg-slate-100 dark:border-slate-600 dark:text-slate-200 dark:hover:bg-slate-800"
      }`}
    >
      {listening ? "⏹ Listening…" : `🎙 ${label}`}
    </button>
  );
}

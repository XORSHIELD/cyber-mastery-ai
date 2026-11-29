/** Browser speech helpers (Web Speech API). No keys, no server round-trip.
 * Recognition: Chrome/Edge only — callers must check `sttSupported()` and
 * hide mic controls otherwise. Synthesis works in all modern browsers. */

interface RecognitionResult {
  readonly transcript: string;
}

interface RecognitionAlternative {
  readonly [index: number]: RecognitionResult | undefined;
  readonly length: number;
}

interface RecognitionEventLike {
  readonly results: {
    readonly [index: number]: RecognitionAlternative | undefined;
    readonly length: number;
  };
}

interface RecognitionErrorLike {
  readonly error: string;
}

interface RecognitionLike {
  lang: string;
  interimResults: boolean;
  maxAlternatives: number;
  onresult: ((e: RecognitionEventLike) => void) | null;
  onerror: ((e: RecognitionErrorLike) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

type RecognitionCtor = new () => RecognitionLike;

function recognitionCtor(): RecognitionCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as unknown as Record<string, unknown>;
  const ctor = w.SpeechRecognition ?? w.webkitSpeechRecognition;
  return (typeof ctor === "function" ? ctor : null) as RecognitionCtor | null;
}

export function sttSupported(): boolean {
  return recognitionCtor() !== null;
}

export function ttsSupported(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}

/** Start one listening turn. Returns a stop function. Exactly one of the
 * callbacks fires. */
export function startListening(
  onText: (text: string) => void,
  onError: (message: string) => void,
  lang = "en-US",
): () => void {
  const Ctor = recognitionCtor();
  if (!Ctor) {
    onError("Speech recognition is not supported in this browser — try Chrome or Edge.");
    return () => {};
  }
  const rec = new Ctor();
  rec.lang = lang;
  rec.interimResults = false;
  rec.maxAlternatives = 1;
  let settled = false;
  const done = (fn: () => void) => {
    if (!settled) {
      settled = true;
      fn();
    }
  };
  rec.onresult = (e) => {
    const text = e.results[0]?.[0]?.transcript ?? "";
    done(() => {
      if (text.trim()) onText(text.trim());
      else onError("Didn't catch that — please try again.");
    });
  };
  rec.onerror = (e) =>
    done(() =>
      onError(
        e.error === "not-allowed" || e.error === "service-not-allowed"
          ? "Microphone access was denied — allow it in the browser address bar."
          : e.error === "no-speech"
            ? "No speech heard — please try again."
            : `Recognition failed (${e.error}).`,
      ),
    );
  rec.onend = () => done(() => onError("No speech heard — please try again."));
  try {
    rec.start();
  } catch {
    done(() => onError("Could not start listening — please try again."));
  }
  return () => {
    try {
      rec.stop();
    } catch {
      /* already stopped */
    }
  };
}

/** Strip markdown so replies read naturally aloud. */
export function stripMarkdown(md: string): string {
  return md
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/[*#`_~>|]/g, "")
    .replace(/^\s*[-+]\s+/gm, "")
    .replace(/\s+/g, " ")
    .trim();
}

let activeEnd: (() => void) | null = null;

export function stopSpeaking(): void {
  if (ttsSupported()) window.speechSynthesis.cancel();
}

/** Queue text as short utterances (reliable in Chrome for long replies). */
export function speak(text: string, rate = 1, onend?: () => void): void {
  if (!ttsSupported()) return;
  stopSpeaking();
  if (activeEnd && activeEnd !== onend) {
    try {
      activeEnd();
    } catch {
      /* stale button already gone */
    }
  }
  activeEnd = onend ?? null;
  const clean = stripMarkdown(text);
  if (!clean) {
    activeEnd = null;
    onend?.();
    return;
  }
  const sentences = clean.match(/[^.!?]+[.!?]+|\S[^.!?]*$/g) ?? [clean];
  const parts: string[] = [];
  let cur = "";
  for (const s of sentences) {
    if (cur && cur.length + s.length > 220) {
      parts.push(cur);
      cur = s;
    } else {
      cur += s;
    }
  }
  if (cur.trim()) parts.push(cur);
  const synth = window.speechSynthesis;
  parts.slice(0, 40).forEach((part, i, arr) => {
    const u = new SpeechSynthesisUtterance(part.trim());
    u.rate = rate;
    u.lang = "en-US";
    if (i === arr.length - 1) {
      u.onend = () => {
        if (activeEnd === onend) activeEnd = null;
        onend?.();
      };
    }
    synth.speak(u);
  });
}

"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { ApiError, resendCode, verifyEmail } from "@/lib/api";
import { useAuth } from "@/lib/auth";

function VerifyInner({ email }: { email: string }) {
  const router = useRouter();
  const { signIn } = useAuth();
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const r = await verifyEmail(email, code.trim());
      await signIn(r.access_token);
      router.replace("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Verification failed.");
    } finally {
      setBusy(false);
    }
  };

  const resend = async () => {
    setError(null);
    setInfo(null);
    try {
      const r = await resendCode(email);
      setInfo(
        r.already_verified
          ? "This email is already verified — please sign in."
          : "A new code is on its way.",
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not resend the code.");
    }
  };

  return (
    <div className="mx-auto max-w-md">
      <h1 className="text-2xl font-bold tracking-tight">Check your email</h1>
      <p className="mt-1 text-slate-600 dark:text-slate-400">
        We sent a 6-digit code to {email || "your address"}. It expires in 10
        minutes.
      </p>
      <form
        onSubmit={submit}
        className="mt-4 flex flex-col gap-3 rounded-lg border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900"
      >
        <label className="flex flex-col gap-1 text-sm font-medium">
          Verification code
          <input
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={12}
            required
            value={code}
            onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))}
            placeholder="123456"
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-center text-xl tracking-widest dark:border-slate-600 dark:bg-slate-800"
          />
        </label>
        {error && (
          <p role="alert" className="text-sm font-medium text-red-700 dark:text-red-400">
            {error}
          </p>
        )}
        {info && <p className="text-sm text-slate-600 dark:text-slate-400">{info}</p>}
        <button
          type="submit"
          disabled={busy || code.trim().length < 4}
          className="rounded-md bg-cyan-700 px-4 py-2 text-sm font-semibold text-white hover:bg-cyan-800 disabled:opacity-60"
        >
          {busy ? "Verifying…" : "Verify and continue"}
        </button>
        <button
          type="button"
          onClick={() => void resend()}
          className="text-sm font-medium text-cyan-700 underline dark:text-cyan-400"
        >
          Resend code
        </button>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Running locally without email set up? The code prints in the backend
          terminal window.
        </p>
      </form>
    </div>
  );
}

export default function VerifyPage() {
  return (
    <Suspense fallback={<p className="text-slate-600 dark:text-slate-400">Loading…</p>}>
      <VerifyPageInner />
    </Suspense>
  );
}

function VerifyPageInner() {
  const params = useSearchParams();
  return <VerifyInner email={params.get("email") ?? ""} />;
}

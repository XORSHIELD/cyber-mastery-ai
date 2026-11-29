"use client";

export function passwordScore(password: string): { score: number; label: string } {
  if (!password) return { score: 0, label: "" };
  let score = 0;
  if (password.length >= 8) score += 1;
  if (password.length >= 12) score += 1;
  if (/[a-z]/.test(password) && /[A-Z]/.test(password)) score += 1;
  if (/\d/.test(password)) score += 1;
  if (/[^A-Za-z0-9]/.test(password)) score += 1;
  const common = ["password", "123456", "qwerty", "letmein", "welcome", "admin"];
  if (common.some((c) => password.toLowerCase().includes(c))) {
    score = Math.min(score, 1);
  }
  const labels = ["", "Weak", "Fair", "Good", "Strong", "Excellent"];
  return { score, label: labels[score] };
}

const COLORS = [
  "bg-slate-200 dark:bg-slate-700",
  "bg-red-500",
  "bg-amber-500",
  "bg-yellow-500",
  "bg-teal-600",
  "bg-teal-700",
];

export default function PasswordStrength({ password }: { password: string }) {
  const { score, label } = passwordScore(password);
  if (!password) return null;
  return (
    <div aria-live="polite">
      <div className="flex gap-1" role="img" aria-label={`Password strength: ${label}`}>
        {[1, 2, 3, 4, 5].map((i) => (
          <div
            key={i}
            className={`h-1.5 flex-1 rounded-full ${i <= score ? COLORS[score] : COLORS[0]}`}
          />
        ))}
      </div>
      <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
        {label}
        {score < 3 && " — try 12+ characters with mixed case, numbers, and symbols."}
      </p>
    </div>
  );
}

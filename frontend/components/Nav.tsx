"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/auth";
import ShieldLogo from "./ShieldLogo";
import ThemeToggle from "./ThemeToggle";

const LINKS = [
  { href: "/", label: "Dashboard" },
  { href: "/topics", label: "Topics" },
  { href: "/tutor", label: "Tutor" },
  { href: "/quiz", label: "Quiz" },
  { href: "/interview", label: "Interview" },
  { href: "/sims", label: "Sims" },
  { href: "/daily", label: "Daily" },
  { href: "/weekly", label: "Weekly" },
  { href: "/tracks", label: "Tracks" },
  { href: "/progress", label: "Progress" },
];

const ADMIN_LINKS = [{ href: "/admin", label: "Admin" }];

export default function Nav() {
  const pathname = usePathname();
  const { user, loading, signOut } = useAuth();

  return (
    <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/90 backdrop-blur dark:border-slate-700 dark:bg-slate-900/90">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-4 px-4 py-3">
        <Link href="/" className="flex items-center gap-2 text-cyan-700 dark:text-cyan-400">
          <ShieldLogo size={30} />
          <span className="text-lg font-bold tracking-tight text-slate-900 dark:text-white">
            XORSHIELD
          </span>
          <span className="hidden text-sm font-normal text-slate-500 sm:inline dark:text-slate-400">
            Cyber Mastery AI
          </span>
        </Link>
        <nav aria-label="Primary" className="flex flex-wrap items-center gap-1">
          {(user?.role === "admin" ? [...LINKS, ...ADMIN_LINKS] : LINKS).map((l) => {
            const active =
              l.href === "/" ? pathname === "/" : pathname.startsWith(l.href);
            return (
              <Link
                key={l.href}
                href={l.href}
                aria-current={active ? "page" : undefined}
                className={
                  active
                    ? "rounded-md bg-cyan-700 px-3 py-1.5 text-sm font-semibold text-white"
                    : "rounded-md px-3 py-1.5 text-sm font-medium text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                }
              >
                {l.label}
              </Link>
            );
          })}
        </nav>
        <div className="ml-auto flex items-center gap-3">
          <ThemeToggle />
          {loading ? null : user ? (
            <>
              <Link
                href="/profile"
                className="hidden text-sm font-medium text-cyan-700 underline sm:inline dark:text-cyan-400"
              >
                {user.display_name}
              </Link>
              <button
                type="button"
                onClick={signOut}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-600 dark:text-slate-200 dark:hover:bg-slate-800"
              >
                Sign out
              </button>
            </>
          ) : (
            <Link
              href="/login"
              className="rounded-md bg-blue-700 px-3 py-1.5 text-sm font-semibold text-white hover:bg-blue-800"
            >
              Sign in
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}

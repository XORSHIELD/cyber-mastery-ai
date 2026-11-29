import type { Metadata } from "next";
import { AuthProvider } from "@/lib/auth";
import Nav from "@/components/Nav";
import "./globals.css";

export const metadata: Metadata = {
  title: "XORSHIELD Cyber Mastery AI",
  description:
    "Learn. Practise. Master. Defend. AI-powered cybersecurity learning platform.",
};

const THEME_INIT = `(function(){try{var t=localStorage.getItem("xorshield.theme");if(t==="dark"||(!t&&matchMedia("(prefers-color-scheme: dark)").matches)){document.documentElement.classList.add("dark")}}catch(e){}})();`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT }} />
      </head>
      <body className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
        <AuthProvider>
          <Nav />
          <main className="mx-auto max-w-6xl px-4 py-6">{children}</main>
          <footer className="mx-auto max-w-6xl px-4 pb-8 pt-4 text-sm text-slate-500 dark:text-slate-400">
            XORSHIELD Cyber Mastery AI · Learn. Practise. Master. Defend. ·
            Original lessons and questions.
          </footer>
        </AuthProvider>
      </body>
    </html>
  );
}

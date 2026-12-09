/** Typed client for the XORSHIELD FastAPI backend. */

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

const RETRY_DELAYS_MS = [2000, 5000, 10000, 20000];

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  // Free-tier hosts sleep when idle: retry idempotent reads while a cold
  // backend wakes up, instead of failing on the first timeout.
  const retryable = !init?.method || init.method === "GET";
  const tries = retryable ? RETRY_DELAYS_MS.length + 1 : 1;
  let res: Response | null = null;
  for (let attempt = 0; attempt < tries; attempt++) {
    try {
      res = await fetch(`${API_BASE}${path}`, {
        ...init,
        headers: {
          "Content-Type": "application/json",
          ...(init?.headers ?? {}),
        },
      });
      break;
    } catch {
      if (attempt + 1 >= tries) {
        throw new ApiError(0, `Backend unreachable at ${API_BASE}. Is it running?`);
      }
      await new Promise((r) => setTimeout(r, RETRY_DELAYS_MS[attempt]));
    }
  }
  const response: Response = res as Response;
  if (!response.ok) {
    const detail = await response
      .json()
      .then((b: unknown) =>
        typeof b === "object" && b !== null && "detail" in b
          ? String((b as { detail: unknown }).detail)
          : response.statusText,
      )
      .catch(() => response.statusText);
    throw new ApiError(response.status, detail);
  }
  return (await response.json()) as T;
}

function authHeaders(token: string): Record<string, string> {
  return { Authorization: `Bearer ${token}` };
}

/* ------------------------------- types -------------------------------- */

export interface Topic {
  id: number;
  slug: string;
  title: string;
  category: string;
  description: string;
  level: string;
  lesson_count: number;
  question_count: number;
}

export interface Lesson {
  id: number;
  topic_id: number;
  title: string;
  body_md: string;
  key_points: string[];
  level: string;
}

export interface TopicDetail {
  topic: Omit<Topic, "lesson_count" | "question_count">;
  lessons: Lesson[];
}

export interface User {
  id: number;
  email: string;
  display_name: string;
  role: string;
  level: string;
  career_path: string;
  xp: number;
  streak_count: number;
}

export interface ProgressTopic {
  slug: string;
  title: string;
  category: string;
  accuracy: number;
  mastery: number;
  seen: number;
  weak: boolean;
  next_review: string;
}

export interface Attempt {
  id: number;
  mode: string;
  title: string;
  num_questions: number;
  correct_count: number;
  score_pct: number;
  band: string;
  duration_seconds: number;
  created_at: string;
}

export interface ScorePoint {
  date: string;
  score_pct: number;
  mode: string;
}

export interface Overview {
  user: {
    display_name: string;
    level: string;
    career_path: string;
    xp: number;
    streak_count: number;
    xp_level: number;
    xp_title: string;
  };
  totals: {
    attempts: number;
    points: number;
    questions: number;
    avg_pct: number;
    avg_duration: number;
    trend_pp: number | null;
  };
  mastery_avg: number;
  by_category: Record<string, { topics: number; mastery: number }>;
  weak: { slug: string; title: string; accuracy: number; mastery: number; seen: number }[];
  strong: { slug: string; title: string; accuracy: number; mastery: number; seen: number }[];
  topics: ProgressTopic[];
  recent_attempts: Attempt[];
  badges: { slug: string; name: string }[];
  score_history: ScorePoint[];
  recommendations: string[];
}

/* -------------------------------- calls -------------------------------- */

export const getTopics = () => request<Topic[]>("/topics");

export const getTopic = (slug: string) =>
  request<TopicDetail>(`/topics/${encodeURIComponent(slug)}`);

export const getOverview = (token: string) =>
  request<Overview>("/progress/overview", {
    headers: authHeaders(token),
  });

export const login = (email: string, password: string) =>
  request<{ access_token: string }>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });

export const register = (
  email: string,
  password: string,
  display_name: string,
  level?: string,
  career_path?: string,
) =>
  request<{
    access_token: string;
    email_delivery?: EmailDelivery;
    email_detail?: string | null;
  }>("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password, display_name, level, career_path }),
  });

export const updateProfile = (
  token: string,
  patch: { display_name?: string; level?: string; career_path?: string },
) =>
  request<User>("/auth/me", {
    method: "PATCH",
    headers: authHeaders(token),
    body: JSON.stringify(patch),
  });

export const verifyEmail = (email: string, code: string) =>
  request<{ verified: boolean; access_token: string }>("/auth/verify", {
    method: "POST",
    body: JSON.stringify({ email, code }),
  });

export type EmailDelivery = "smtp" | "console" | "failed" | "none";

export const resendCode = (email: string) =>
  request<{
    sent: boolean;
    already_verified: boolean;
    email_delivery?: EmailDelivery;
    email_detail?: string | null;
  }>("/auth/resend", {
    method: "POST",
    body: JSON.stringify({ email }),
  });

export const changePassword = (
  token: string,
  body: { current_password: string; new_password: string },
) =>
  request<{ changed: boolean }>("/auth/password", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });

export const deleteAccount = (token: string) =>
  request<{ deleted: boolean }>("/auth/me", {
    method: "DELETE",
    headers: authHeaders(token),
  });

export const getMe = (token: string) =>
  request<User>("/auth/me", { headers: authHeaders(token) });

export interface DailyPack {
  day: string;
  sections: { key: string; label: string; question_ids: number[] }[];
  questions: {
    id: number;
    topic_slug: string;
    qtype: string;
    difficulty: number;
    prompt: string;
    options: string[] | null;
    interview_role: string;
  }[];
  completed: boolean;
}

export const getDaily = (token: string) =>
  request<DailyPack>("/daily", { headers: authHeaders(token) });

export const getAttempts = (token: string) =>
  request<Attempt[]>("/attempts", { headers: authHeaders(token) });

export interface WeeklyPack {
  week: string;
  sections: { key: string; label: string; question_ids: number[] }[];
  questions: {
    id: number;
    topic_slug: string;
    qtype: string;
    difficulty: number;
    prompt: string;
    options: string[] | null;
    interview_role: string;
  }[];
  completed: boolean;
}

export const getWeekly = (token: string) =>
  request<WeeklyPack>("/weekly", { headers: authHeaders(token) });

export interface MonthlyReport {
  month: string;
  attempts: number;
  questions: number;
  avg_score: number;
  xp_earned: number;
  active_days: number;
  weak: { slug: string; title: string; accuracy: number }[];
  strong: { slug: string; title: string; mastery: number }[];
}

export const getMonthly = (token: string, month?: string) =>
  request<MonthlyReport>(`/progress/monthly${month ? `?month=${month}` : ""}`, {
    headers: authHeaders(token),
  });

export interface CheckQuestion {
  id: number;
  topic_slug: string;
  qtype: string;
  difficulty: number;
  prompt: string;
  options: string[] | null;
  interview_role: string;
}

export interface ChatReply {
  reply_md: string;
  provider: string;
  check_question: CheckQuestion | null;
}

export const chatTutor = (
  token: string,
  message: string,
  topic_slug?: string,
  history?: { role: string; content: string }[],
) =>
  request<ChatReply>("/tutor/chat", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ message, topic_slug: topic_slug ?? null, history: history ?? [] }),
  });

export interface GradedAnswer {
  question_id: number;
  response: string;
  points: number;
  max_points: number;
  correct: boolean;
  feedback: string;
  explanation: string;
  correct_answer: string;
  rubric_scores: { earned: number; total: number; items: Record<string, number> } | null;
}

export interface FollowupOut {
  newly_covered: string[];
  covered: string[];
  still_missing: string[];
  followup_prompt: string | null;
  points: number;
}

export const followup = (
  token: string,
  body: { question_id: number; response: string; covered_labels?: string[] },
) =>
  request<FollowupOut>("/interview/followup", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });

export interface AttemptReport {
  attempt_id: number;
  mode: string;
  score_pct: number;
  band: string;
  correct_count: number;
  num_questions: number;
  duration_seconds: number;
  answers: GradedAnswer[];
  recommendations: string[];
  xp_earned: number;
  badges_earned: string[];
  certificate: string | null;
}

export interface QuizQuestion {
  id: number;
  topic_slug: string;
  qtype: string;
  difficulty: number;
  prompt: string;
  options: string[] | { left: string[]; right: string[] } | null;
  interview_role: string;
}

export const generateQuestions = (
  token: string,
  body: {
    topic_slug?: string | null;
    track_slug?: string | null;
    difficulty?: number[] | null;
    qtypes?: string[] | null;
    count?: number;
    include_revision?: boolean;
  },
) =>
  request<QuizQuestion[]>("/quiz/generate", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });

export interface Track {
  slug: string;
  name: string;
  vendor: string;
  description: string;
}

export const getTracks = () => request<Track[]>("/tracks");

export interface TrackDetail {
  track: Track & { topic_slugs: string[] };
  topics: {
    slug: string;
    title: string;
    mastery: number;
    accuracy: number;
    seen: number;
  }[];
  mastery_avg: number;
  mock_hint: string;
}

export const getTrackDetail = (token: string, slug: string) =>
  request<TrackDetail>(`/tracks/${encodeURIComponent(slug)}`, {
    headers: authHeaders(token),
  });

export interface Transcript {
  id: number;
  user_id: number;
  attempt_id: number | null;
  kind: string;
  text: string;
  created_at: string;
}

export const saveTranscript = (
  token: string,
  body: { kind: string; text: string; attempt_id?: number | null },
) =>
  request<{ id: number }>("/voice/transcripts", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });

export interface InterviewRole {
  slug: string;
  title: string;
}

export interface InterviewPack {
  role: string;
  questions: QuizQuestion[];
  answer_hint: string;
}

export const getRoles = () => request<InterviewRole[]>("/interview/roles");

export const generateInterview = (token: string, body: { role: string; count?: number }) =>
  request<InterviewPack>("/interview/generate", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });

export interface SimSummary {
  slug: string;
  title: string;
  category: string;
  briefing: string;
  steps: number;
  max_points: number;
}

export interface SimStep {
  index: number;
  prompt: string;
  artifact_md: string;
  options: string[] | null;
  type: string;
  points: number;
}

export interface SimDetail {
  slug: string;
  title: string;
  category: string;
  briefing: string;
  max_points: number;
  steps: SimStep[];
}

export interface SimGradedStep {
  index: number;
  response: string;
  points: number;
  max_points: number;
  correct: boolean;
  feedback: string;
  debrief: string;
}

export interface SimReport {
  attempt_id: number;
  score_pct: number;
  band: string;
  points: number;
  max_points: number;
  steps: SimGradedStep[];
  xp_earned: number;
  badges_earned: string[];
}

export interface AcademyLab {
  slug: string;
  title: string;
  category: string;
  briefing: string;
  steps: number;
  max_points: number;
}

export interface AcademyExamStatus {
  level: number;
  title: string;
  attempts: number;
  best_score: number | null;
  passed: boolean;
  certificate: string | null;
}

export interface Certificate {
  level: number;
  verify_id: string;
  score_pct: number;
  issued_at: string;
  display_name: string;
}

export interface AcademyLevelReport {
  level: number;
  title: string;
  mastery: number;
  topics: number;
  best_exam: number | null;
  passed: boolean;
}

export interface AcademyReport {
  mastery: number;
  rank_title: string;
  levels: AcademyLevelReport[];
  exams_passed: number;
  certificates: Certificate[];
  weak: string[];
  strong: string[];
  flash_due: number;
  flash_reviewed: number;
}

export const getAcademyLabs = () => request<AcademyLab[]>("/academy/labs");

export const getAcademyExams = (token: string) =>
  request<AcademyExamStatus[]>("/academy/exams", {
    headers: authHeaders(token),
  });

export const generateLevelExam = (token: string, level: number, count = 12) =>
  request<QuizQuestion[]>("/academy/exams/generate", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ level, count }),
  });

export const getCertificates = (token: string) =>
  request<Certificate[]>("/academy/certificates", {
    headers: authHeaders(token),
  });

export const verifyCertificate = (code: string) =>
  request<Certificate>(
    `/academy/certificates/verify/${encodeURIComponent(code.trim())}`,
  );

export const getAcademyReport = (token: string) =>
  request<AcademyReport>("/academy/report", {
    headers: authHeaders(token),
  });

export const getSims = () => request<SimSummary[]>("/sims");

export const getSim = (slug: string) =>
  request<SimDetail>(`/sims/${encodeURIComponent(slug)}`);

export const submitSim = (
  token: string,
  slug: string,
  body: { answers: { index: number; response: string }[]; duration_seconds?: number },
) =>
  request<SimReport>(`/sims/${encodeURIComponent(slug)}/submit`, {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });

export interface AdminStats {
  users: number;
  attempts: number;
  answers: number;
  questions: number;
  recent_audit: { id: number; action: string; detail: string; created_at: string }[];
}

export interface AdminUser {
  id: number;
  email: string;
  display_name: string;
  role: string;
  level: string;
  career_path: string;
  xp: number;
  streak_count: number;
}

export interface AdminActivity {
  since_boot_seconds: number;
  paths: { path: string; total: number; errors: number }[];
  recent_errors: { path: string; status: number; at: number }[];
}

export interface AdminSettings {
  ai_enabled: boolean;
  openai_configured: boolean;
  openai_model: string;
}

const ah = (token: string) => authHeaders(token);

export const adminStats = (token: string) =>
  request<AdminStats>("/admin/stats", { headers: ah(token) });
export const adminUsers = (token: string) =>
  request<AdminUser[]>("/admin/users", { headers: ah(token) });
export const adminPatchUser = (token: string, id: number, patch: object) =>
  request<AdminUser>(`/admin/users/${id}`, {
    method: "PATCH",
    headers: ah(token),
    body: JSON.stringify(patch),
  });
export const adminQuestions = (token: string, topic?: string, validated?: string) => {
  const q = new URLSearchParams();
  if (topic) q.set("topic_slug", topic);
  if (validated) q.set("validated", validated);
  const s = q.toString();
  return request<QuizQuestion[]>(`/admin/questions${s ? `?${s}` : ""}`, {
    headers: ah(token),
  });
};
export const adminSaveQuestion = (token: string, id: number | null, body: object) =>
  request<QuizQuestion & { validated: number }>(
    id === null ? "/admin/questions" : `/admin/questions/${id}`,
    { method: id === null ? "POST" : "PATCH", headers: ah(token), body: JSON.stringify(body) },
  );
export interface DraftOut {
  drafts: Record<string, unknown>[];
  warnings: string[];
  topic_slug: string;
}

export const adminDraftQuestions = (
  token: string,
  body: { topic_slug: string; qtype?: string; difficulty?: number; count?: number },
) =>
  request<DraftOut>("/admin/questions/draft", {
    method: "POST",
    headers: ah(token),
    body: JSON.stringify(body),
  });
export const adminDeleteQuestion = (token: string, id: number) =>
  request<{ deleted: number }>(`/admin/questions/${id}`, {
    method: "DELETE",
    headers: ah(token),
  });
export const adminCreateTopic = (token: string, body: object) =>
  request<Topic>("/admin/topics", { method: "POST", headers: ah(token), body: JSON.stringify(body) });
export const adminDeleteTopic = (token: string, slug: string) =>
  request<{ deleted: string }>(`/admin/topics/${encodeURIComponent(slug)}`, {
    method: "DELETE",
    headers: ah(token),
  });
export const adminSaveLesson = (token: string, id: number | null, body: object) =>
  request<Lesson>(id === null ? "/admin/lessons" : `/admin/lessons/${id}`, {
    method: id === null ? "POST" : "PATCH",
    headers: ah(token),
    body: JSON.stringify(body),
  });
export const adminDeleteLesson = (token: string, id: number) =>
  request<{ deleted: number }>(`/admin/lessons/${id}`, {
    method: "DELETE",
    headers: ah(token),
  });
export const adminSaveTrack = (token: string, slug: string | null, body: object) =>
  request<Track>(slug === null ? "/admin/tracks" : `/admin/tracks/${encodeURIComponent(slug)}`, {
    method: slug === null ? "POST" : "PATCH",
    headers: ah(token),
    body: JSON.stringify(body),
  });
export const adminDeleteTrack = (token: string, slug: string) =>
  request<{ deleted: string }>(`/admin/tracks/${encodeURIComponent(slug)}`, {
    method: "DELETE",
    headers: ah(token),
  });
export const adminSettings = (token: string) =>
  request<AdminSettings>("/admin/settings", { headers: ah(token) });
export const adminPatchSettings = (token: string, body: { ai_enabled: boolean }) =>
  request<{ ai_enabled: boolean }>("/admin/settings", {
    method: "PATCH",
    headers: ah(token),
    body: JSON.stringify(body),
  });
export const adminActivity = (token: string) =>
  request<AdminActivity>("/admin/activity", { headers: ah(token) });

export interface AcademyTopicRef {
  slug: string;
  title: string;
  description: string;
  level: string;
}

export interface AcademyLevel {
  level: number;
  title: string;
  description: string;
  topics: AcademyTopicRef[];
}

export interface Protocol {
  id: number;
  port: number;
  service: string;
  full_name: string;
  transport: string;
  category: string;
  purpose: string;
  how_it_works: string;
  apps: string[];
  security: string;
  vulns: string;
  nmap: string;
  wireshark: string;
  hardening: string;
  scenario: string;
  memory_trick: string;
  risk: string;
  port_note: string;
}

export const getAcademyCurriculum = () =>
  request<AcademyLevel[]>("/academy/curriculum");

export const getProtocols = (filters?: {
  category?: string;
  transport?: string;
  risk?: string;
  q?: string;
}) => {
  const p = new URLSearchParams();
  if (filters?.category) p.set("category", filters.category);
  if (filters?.transport) p.set("transport", filters.transport);
  if (filters?.risk) p.set("risk", filters.risk);
  if (filters?.q) p.set("q", filters.q);
  const s = p.toString();
  return request<Protocol[]>(`/academy/protocols${s ? `?${s}` : ""}`);
};

export const getProtocol = (port: number) =>
  request<Protocol>(`/academy/protocols/${port}`);

export interface AcademyRank {
  mastery: number;
  rank: number;
  title: string;
  next_title: string | null;
  next_at: number | null;
}

export interface LeaderboardEntry {
  rank: number;
  display_name: string;
  xp: number;
  accuracy: number;
  questions: number;
  level: string;
}

export interface Leaderboard {
  scope: string;
  total: number;
  entries: LeaderboardEntry[];
}

export interface LeaderboardMe {
  rank: number | null;
  total: number;
  entry: LeaderboardEntry | null;
}

export const getAcademyRank = (token: string) =>
  request<AcademyRank>("/academy/rank", { headers: authHeaders(token) });

export const getLeaderboard = (scope: string) =>
  request<Leaderboard>(`/academy/leaderboard?scope=${encodeURIComponent(scope)}`);

export const getLeaderboardMe = (token: string, scope: string) =>
  request<LeaderboardMe>(
    `/academy/leaderboard/me?scope=${encodeURIComponent(scope)}`,
    { headers: authHeaders(token) },
  );

export interface Flashcard {
  port: number;
  service: string;
  full_name: string;
  category: string;
  box: number;
  reviews: number;
  next_review: string;
}

export interface FlashSchedule {
  due: number;
  reviewed: number;
  total: number;
  boxes: Record<string, number>;
  cards: {
    port: number;
    service: string;
    full_name: string;
    category: string;
    box: number;
    reviews: number;
    next_review: string;
    last_result: string;
  }[];
}

export const getSchedule = (token: string) =>
  request<FlashSchedule>("/academy/schedule", {
    headers: authHeaders(token),
  });

export interface FlashReview {
  port: number;
  box: number;
  next_review: string;
  xp_earned: number;
}

export const getFlashcards = (token: string, count = 12) =>
  request<Flashcard[]>(`/academy/flashcards?count=${count}`, {
    headers: authHeaders(token),
  });

export const reviewFlashcard = (
  token: string,
  body: { port: number; result: "know" | "practice" | "dontknow" },
) =>
  request<FlashReview>("/academy/flashcards/review", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });

export const submitAttempt = (
  token: string,
  body: {
    mode?: string;
    title?: string;
    topic_slug?: string | null;
    answers: { question_id: number; response: string }[];
    duration_seconds?: number;
    meta?: Record<string, string | number>;
  },
) =>
  request<AttemptReport>("/attempts/submit", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ mode: "practice", ...body }),
  });

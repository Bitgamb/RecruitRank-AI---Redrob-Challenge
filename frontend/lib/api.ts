export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ?? "http://localhost:8000";

export type CandidateSummary = {
  candidate_id: string;
  headline: string;
  current_title: string;
  current_industry: string;
  years_of_experience: number;
  location: string;
  country: string;
  open_to_work: boolean;
  notice_period_days: number;
  recruiter_response_rate: number;
  top_skills: string[];
  score?: number | null;
  reasoning?: string | null;
};

export type RankingRow = {
  rank: number;
  candidate_id: string;
  score: number;
  raw_score: number;
  reasoning: string;
  summary?: CandidateSummary;
  breakdown?: Record<string, unknown>;
};

export type RankingSummary = {
  score_distribution?: {
    min?: number | null;
    max?: number | null;
    average?: number | null;
  };
  experience_distribution?: Record<string, number>;
  behavioral_availability_distribution?: Record<string, number>;
  skill_match_distribution?: Record<string, number>;
  location_distribution?: Record<string, number>;
  [key: string]: unknown;
};

export type LatestRun = {
  run_id?: string;
  created_at?: string;
  elapsed_seconds?: number;
  total_candidates?: number;
  output_csv?: string;
  breakdown_json?: string;
  top_score?: number;
  validator?: { ok: boolean; output: string };
  summary?: RankingSummary;
  rows: RankingRow[];
};

export type DatasetStats = {
  candidates_path?: string;
  candidates_file_exists?: boolean;
  total_candidates?: number;
  file_size_mb?: number;
  jd_loaded?: boolean;
  latest_run?: Record<string, unknown> | null;
};

export type ParsedJobDescription = {
  source_path?: string;
  raw_text: string;
  structured?: {
    role_title?: string;
    must_have_requirements?: string[];
    preferred_requirements?: string[];
    disqualifiers?: string[];
    experience_expectation?: string;
    location_logistics?: string[];
    recruiter_interpretation?: string;
    [key: string]: unknown;
  };
};

export async function getJson<T>(path: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
    if (!res.ok) return fallback;
    return (await res.json()) as T;
  } catch {
    return fallback;
  }
}

export async function postJson<T>(path: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(`${API_BASE}${path}`, { method: "POST", cache: "no-store" });
    if (!res.ok) return fallback;
    return (await res.json()) as T;
  } catch {
    return fallback;
  }
}

export function apiUrl(path: string) {
  return `${API_BASE}${path}`;
}

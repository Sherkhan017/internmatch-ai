export interface User {
  id: number;
  email: string;
  full_name: string;
  preferred_language: string;
  is_active: boolean;
}

export interface ProfileSkill {
  id: number;
  name: string;
  category: string;
  proficiency: string;
  source: string;
}

export interface CandidateProfile {
  id: number;
  education: string;
  experience_level: string;
  preferred_roles: string[];
  preferred_locations: string[];
  languages: string[];
  summary: string;
  skills: ProfileSkill[];
}

export interface Resume {
  id: number;
  filename: string;
  file_type: string;
  status: string;
  parsed_data: {
    full_name?: string;
    education?: string;
    experience_level?: string;
    skills?: string[];
    languages?: string[];
    preferred_roles?: string[];
    preferred_locations?: string[];
    projects?: string[];
    experience?: string[];
    summary?: string;
    confidence_notes?: string[];
  };
  uploaded_at: string;
}

export interface ResumeAnalysis {
  full_name: string;
  education: string;
  experience_level: string;
  skills: string[];
  languages: string[];
  preferred_roles: string[];
  preferred_locations: string[];
  projects: string[];
  experience: string[];
  summary: string;
  raw_text_preview: string;
  confidence_notes: string[];
}

export interface JobSkillInfo {
  name: string;
  is_required: boolean;
}

export interface Job {
  id: number;
  title: string;
  company: string;
  description: string;
  experience_level: string;
  employment_type: string;
  location: string;
  work_mode: string;
  salary_range: string;
  required_languages: string[];
  application_url: string;
  source: string;
  is_demo: boolean;
  skills: JobSkillInfo[];
  published_at: string | null;
  expires_at: string | null;
  created_at: string;
}

export interface JobListResponse {
  jobs: Job[];
  total: number;
  page: number;
  per_page: number;
}

export interface MatchResult {
  id: number;
  job_id: number;
  job_title: string;
  company: string;
  overall_score: number;
  skills_score: number;
  semantic_score: number;
  experience_score: number;
  location_score: number;
  language_score: number;
  matched_skills: string[];
  missing_skills: string[];
  strengths: string[];
  weaknesses: string[];
  recommendation: string;
  created_at: string;
}

export interface MatchListResponse {
  results: MatchResult[];
  total: number;
}

export interface GapAnalysis {
  target_role: string;
  current_skills: string[];
  missing_required: string[];
  missing_preferred: string[];
  transferable_skills: string[];
  priority_skills: string[];
}

export interface RoadmapTask {
  id?: number;
  week_number: number;
  title: string;
  description: string;
  skill_name: string;
  is_completed: boolean;
}

export interface Roadmap {
  id: number;
  target_role: string;
  total_weeks: number;
  tasks: RoadmapTask[];
}

export interface ApplicationItem {
  id: number;
  job_id: number;
  job_title: string;
  company: string;
  status: 'saved' | 'applied' | 'interview' | 'offer' | 'rejected';
  notes: string;
  applied_at: string | null;
  interview_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface DashboardSummary {
  total_jobs_analyzed: number;
  best_match_score: number;
  average_match_score: number;
  saved_jobs_count: number;
  applications_count: number;
  interviews_upcoming: number;
  top_missing_skills: string[];
  recent_matches: {
    match_id: number;
    job_id: number;
    job_title: string;
    company: string;
    score: number;
  }[];
}

export interface InterviewPrep {
  job_title: string;
  company: string;
  experience_level: string;
  technical_questions: { category: string; question: string; answer_hint: string }[];
  hr_questions: { q: string; hint: string }[];
  topics_to_revise: string[];
  practical_exercises: { skill: string; exercise: string }[];
  tips: string[];
}

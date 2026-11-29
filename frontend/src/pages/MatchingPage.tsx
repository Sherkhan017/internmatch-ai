import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { CheckCircle2, Compass, Sparkles, Target, XCircle } from 'lucide-react';
import api from '../services/api';
import { MatchListResponse, MatchResult, Resume } from '../types';
import { ScoreBadge } from '../components/ScoreBadge';

export const MatchingPage: React.FC = () => {
  const navigate = useNavigate();
  const [matches, setMatches] = useState<MatchResult[]>([]);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedResumeId, setSelectedResumeId] = useState<number | ''>('');
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);

  const loadData = async () => {
    setLoading(true);
    try {
      const [matchRes, resumeRes] = await Promise.all([
        api.get<MatchListResponse>('/matching/results'),
        api.get<Resume[]>('/resumes'),
      ]);
      setMatches(matchRes.data.results);
      const analyzed = resumeRes.data.filter((r) => r.status === 'analyzed');
      setResumes(analyzed);
      if (analyzed.length > 0 && !selectedResumeId) {
        setSelectedResumeId(analyzed[0].id);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleRunMatching = async () => {
    if (!selectedResumeId) return;
    setRunning(true);
    try {
      const res = await api.post<MatchResult[]>('/matching/analyze', {
        resume_id: Number(selectedResumeId),
      });
      setMatches(res.data);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">AI Matching Results</h1>
          <p className="text-sm text-slate-500 mt-1">
            Explainable heuristic compatibility scores (Skills 40%, Semantic 30%, Experience 15%, Location 10%, Language 5%).
          </p>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={selectedResumeId}
            onChange={(e) => setSelectedResumeId(e.target.value ? Number(e.target.value) : '')}
            className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
          >
            <option value="">Select analyzed CV...</option>
            {resumes.map((r) => (
              <option key={r.id} value={r.id}>
                {r.filename}
              </option>
            ))}
          </select>
          <button
            onClick={handleRunMatching}
            disabled={!selectedResumeId || running}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-50"
          >
            <Sparkles className="w-4 h-4" />
            {running ? 'Running...' : 'Run Matching'}
          </button>
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center py-20">
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
        </div>
      ) : matches.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center space-y-3">
          <p className="text-slate-600 text-sm">No matching results yet.</p>
          <Link
            to="/resumes"
            className="inline-block px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium"
          >
            Upload & Analyze a CV First
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {matches.map((m) => (
            <div key={m.id} className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <Link
                    to={`/jobs/${m.job_id}`}
                    className="text-lg font-bold text-slate-900 hover:text-indigo-600"
                  >
                    {m.job_title}
                  </Link>
                  <p className="text-sm text-slate-500">{m.company}</p>
                </div>
                <div className="flex items-center gap-3">
                  <ScoreBadge score={m.overall_score} size="lg" />
                </div>
              </div>

              <p className="text-sm font-medium text-indigo-700">{m.recommendation}</p>

              {/* Dimension Breakdown */}
              <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
                {[
                  { label: 'Skills (40%)', val: m.skills_score },
                  { label: 'Semantic (30%)', val: m.semantic_score },
                  { label: 'Experience (15%)', val: m.experience_score },
                  { label: 'Location (10%)', val: m.location_score },
                  { label: 'Language (5%)', val: m.language_score },
                ].map((dim) => (
                  <div key={dim.label} className="p-2.5 rounded-lg bg-slate-50 border border-slate-100">
                    <p className="text-slate-500">{dim.label}</p>
                    <p className="font-bold text-slate-900 text-sm mt-0.5">{Math.round(dim.val)}%</p>
                  </div>
                ))}
              </div>

              <div className="grid md:grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="font-medium text-emerald-700 flex items-center gap-1.5 mb-1.5">
                    <CheckCircle2 className="w-4 h-4" /> Matched Skills & Strengths
                  </p>
                  <div className="flex flex-wrap gap-1.5 mb-2">
                    {m.matched_skills.map((s) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 text-xs">
                        {s}
                      </span>
                    ))}
                  </div>
                  <ul className="text-xs text-slate-600 space-y-1">
                    {m.strengths.map((st, idx) => (
                      <li key={idx}>• {st}</li>
                    ))}
                  </ul>
                </div>

                <div>
                  <p className="font-medium text-rose-700 flex items-center gap-1.5 mb-1.5">
                    <XCircle className="w-4 h-4" /> Missing Skills & Gaps
                  </p>
                  <div className="flex flex-wrap gap-1.5 mb-2">
                    {m.missing_skills.map((s) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-rose-50 text-rose-700 text-xs">
                        {s}
                      </span>
                    ))}
                  </div>
                  <ul className="text-xs text-slate-600 space-y-1">
                    {m.weaknesses.map((w, idx) => (
                      <li key={idx}>• {w}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex flex-wrap gap-3">
                <button
                  onClick={() => navigate(`/skill-gap?match_id=${m.id}`)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  <Target className="w-3.5 h-3.5" /> Skill Gap Analysis
                </button>
                <button
                  onClick={() => navigate(`/roadmap?match_id=${m.id}`)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-50 text-indigo-700 text-xs font-medium hover:bg-indigo-100"
                >
                  <Compass className="w-3.5 h-3.5" /> Generate Learning Roadmap
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

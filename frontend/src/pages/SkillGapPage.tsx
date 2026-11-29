import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Compass, Target } from 'lucide-react';
import api from '../services/api';
import { GapAnalysis, MatchListResponse, MatchResult } from '../types';

export const SkillGapPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [matches, setMatches] = useState<MatchResult[]>([]);
  const [selectedMatchId, setSelectedMatchId] = useState<string>(searchParams.get('match_id') || '');
  const [gap, setGap] = useState<GapAnalysis | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get<MatchListResponse>('/matching/results').then((res) => {
      setMatches(res.data.results);
      if (!selectedMatchId && res.data.results.length > 0) {
        setSelectedMatchId(String(res.data.results[0].id));
      }
    });
  }, []);

  useEffect(() => {
    if (!selectedMatchId) return;
    setLoading(true);
    api
      .get<GapAnalysis>('/skills/gap-analysis', { params: { match_id: selectedMatchId } })
      .then((res) => setGap(res.data))
      .finally(() => setLoading(false));
  }, [selectedMatchId]);

  return (
    <div className="max-w-4xl space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Skill Gap Analysis</h1>
          <p className="text-sm text-slate-500 mt-1">
            Compare your current skills against a specific target vacancy.
          </p>
        </div>

        <select
          value={selectedMatchId}
          onChange={(e) => setSelectedMatchId(e.target.value)}
          className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
        >
          <option value="">Select matched job...</option>
          {matches.map((m) => (
            <option key={m.id} value={m.id}>
              {m.job_title} — {m.company} ({Math.round(m.overall_score)}%)
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
        </div>
      ) : !gap ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-sm text-slate-500">
          Run AI matching first to analyze your skill gaps for a vacancy.
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Target className="w-5 h-5 text-indigo-600" /> Target Role: {gap.target_role}
            </h2>
            <button
              onClick={() => navigate(`/roadmap?match_id=${selectedMatchId}`)}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              <Compass className="w-4 h-4" /> Build Learning Roadmap
            </button>
          </div>

          <div className="grid sm:grid-cols-2 gap-6">
            <div>
              <h3 className="text-sm font-semibold text-emerald-700 mb-2">Skills You Already Have</h3>
              <div className="flex flex-wrap gap-1.5">
                {gap.current_skills.length > 0 ? (
                  gap.current_skills.map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 text-xs font-medium">
                      {s}
                    </span>
                  ))
                ) : (
                  <p className="text-xs text-slate-500">None matched yet.</p>
                )}
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-rose-700 mb-2">Missing Required Skills</h3>
              <div className="flex flex-wrap gap-1.5">
                {gap.missing_required.length > 0 ? (
                  gap.missing_required.map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-full bg-rose-50 text-rose-700 text-xs font-medium">
                      {s}
                    </span>
                  ))
                ) : (
                  <p className="text-xs text-slate-500">All required skills covered!</p>
                )}
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-amber-700 mb-2">Missing Preferred Skills</h3>
              <div className="flex flex-wrap gap-1.5">
                {gap.missing_preferred.length > 0 ? (
                  gap.missing_preferred.map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-full bg-amber-50 text-amber-700 text-xs font-medium">
                      {s}
                    </span>
                  ))
                ) : (
                  <p className="text-xs text-slate-500">All preferred skills covered!</p>
                )}
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-indigo-700 mb-2">Transferable Skills</h3>
              <div className="flex flex-wrap gap-1.5">
                {gap.transferable_skills.length > 0 ? (
                  gap.transferable_skills.map((s) => (
                    <span key={s} className="px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 text-xs font-medium">
                      {s}
                    </span>
                  ))
                ) : (
                  <p className="text-xs text-slate-500">No transferable paths detected.</p>
                )}
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-slate-100">
            <h3 className="text-sm font-semibold text-slate-900 mb-2">Recommended Learning Priority</h3>
            <ol className="list-decimal pl-5 text-sm text-slate-700 space-y-1">
              {gap.priority_skills.map((s) => (
                <li key={s}>{s}</li>
              ))}
            </ol>
          </div>
        </div>
      )}
    </div>
  );
};

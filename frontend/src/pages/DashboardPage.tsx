import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import {
  Bookmark,
  Briefcase,
  Calendar,
  FileText,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import api from '../services/api';
import { DashboardSummary } from '../types';
import { useAuth } from '../contexts/AuthContext';
import { useI18n } from '../contexts/I18nContext';
import { ScoreBadge } from '../components/ScoreBadge';

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const { t } = useI18n();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<DashboardSummary>('/dashboard/summary')
      .then((res) => setSummary(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
      </div>
    );
  }

  const stats = [
    { label: t('analyzedJobs'), value: summary?.total_jobs_analyzed ?? 0, icon: Sparkles, color: 'text-indigo-600 bg-indigo-50' },
    { label: t('bestMatch'), value: `${summary?.best_match_score ?? 0}%`, icon: TrendingUp, color: 'text-emerald-600 bg-emerald-50' },
    { label: t('savedJobs'), value: summary?.saved_jobs_count ?? 0, icon: Bookmark, color: 'text-amber-600 bg-amber-50' },
    { label: t('submittedApps'), value: summary?.applications_count ?? 0, icon: Briefcase, color: 'text-blue-600 bg-blue-50' },
    { label: t('upcomingInterviews'), value: summary?.interviews_upcoming ?? 0, icon: Calendar, color: 'text-purple-600 bg-purple-50' },
  ];

  const chartData =
    summary?.recent_matches.map((m) => ({
      name: m.job_title.length > 18 ? m.job_title.slice(0, 18) + '…' : m.job_title,
      score: m.score,
    })) ?? [];

  return (
    <div className="space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            {t('welcome')}, {user?.full_name}
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            All metrics below are calculated directly from your database records.
          </p>
        </div>
        <div className="flex gap-3">
          <Link
            to="/resumes"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
          >
            <FileText className="w-4 h-4" /> Upload CV
          </Link>
          <Link
            to="/jobs"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-slate-200 bg-white text-slate-700 text-sm font-medium hover:bg-slate-50"
          >
            Browse Jobs
          </Link>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <div key={stat.label} className="bg-white rounded-xl border border-slate-200 p-4">
              <div className={`w-9 h-9 rounded-lg flex items-center justify-center ${stat.color} mb-3`}>
                <Icon className="w-4 h-4" />
              </div>
              <p className="text-2xl font-bold text-slate-900">{stat.value}</p>
              <p className="text-xs text-slate-500 mt-0.5">{stat.label}</p>
            </div>
          );
        })}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Top Matches Chart */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-900 mb-4">Top Vacancy Match Scores</h2>
          {chartData.length === 0 ? (
            <div className="py-12 text-center text-sm text-slate-500">
              No matching results yet. Upload a CV and run AI matching to see your scores.
            </div>
          ) : (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="score" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        {/* Missing Skills & Recent Matches */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-6">
          <div>
            <h2 className="font-semibold text-slate-900 mb-3">Top Skill Gaps Across Vacancies</h2>
            {summary && summary.top_missing_skills.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {summary.top_missing_skills.map((skill) => (
                  <span
                    key={skill}
                    className="px-3 py-1 rounded-full bg-rose-50 text-rose-700 border border-rose-200 text-xs font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">Run matching to identify your priority skill gaps.</p>
            )}
          </div>

          <div>
            <h2 className="font-semibold text-slate-900 mb-3">Best Matching Roles</h2>
            {summary && summary.recent_matches.length > 0 ? (
              <div className="space-y-2.5">
                {summary.recent_matches.map((m) => (
                  <Link
                    key={m.job_id}
                    to={`/jobs/${m.job_id}`}
                    className="flex items-center justify-between p-3 rounded-lg border border-slate-100 hover:bg-slate-50"
                  >
                    <div>
                      <p className="text-sm font-medium text-slate-900">{m.job_title}</p>
                      <p className="text-xs text-slate-500">{m.company}</p>
                    </div>
                    <ScoreBadge score={m.score} />
                  </Link>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">No matches recorded yet.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

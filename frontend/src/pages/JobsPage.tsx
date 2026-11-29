import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bookmark, Briefcase, MapPin, Search } from 'lucide-react';
import api from '../services/api';
import { Job, JobListResponse } from '../types';
import { useI18n } from '../contexts/I18nContext';

export const JobsPage: React.FC = () => {
  const { t } = useI18n();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [level, setLevel] = useState('');
  const [workMode, setWorkMode] = useState('');
  const [loading, setLoading] = useState(true);
  const [savedIds, setSavedIds] = useState<Set<number>>(new Set());

  const fetchJobs = async () => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { page, per_page: 12 };
      if (search) params.search = search;
      if (level) params.experience_level = level;
      if (workMode) params.work_mode = workMode;

      const [jobsRes, savedRes] = await Promise.all([
        api.get<JobListResponse>('/jobs', { params }),
        api.get<{ job_id: number }[]>('/saved-jobs'),
      ]);
      setJobs(jobsRes.data.jobs);
      setTotal(jobsRes.data.total);
      setSavedIds(new Set(savedRes.data.map((s) => s.job_id)));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchJobs();
  }, [page, level, workMode]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    fetchJobs();
  };

  const toggleSave = async (jobId: number) => {
    if (savedIds.has(jobId)) {
      await api.delete(`/saved-jobs/${jobId}`);
      const next = new Set(savedIds);
      next.delete(jobId);
      setSavedIds(next);
    } else {
      await api.post(`/saved-jobs/${jobId}`);
      setSavedIds(new Set(savedIds).add(jobId));
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Job Search</h1>
          <p className="text-xs text-slate-500 mt-1">{t('demoNotice')}</p>
        </div>
        <span className="text-sm text-slate-500">{total} vacancies found</span>
      </div>

      {/* Filters */}
      <form onSubmit={handleSearchSubmit} className="bg-white rounded-xl border border-slate-200 p-4 flex flex-wrap gap-3">
        <div className="flex-1 min-w-[200px] relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search role, company, or keyword..."
            className="w-full pl-9 pr-3 py-2 rounded-lg border border-slate-300 text-sm"
          />
        </div>

        <select
          value={level}
          onChange={(e) => { setLevel(e.target.value); setPage(1); }}
          className="px-3 py-2 rounded-lg border border-slate-300 text-sm"
        >
          <option value="">All Levels</option>
          <option value="internship">Internship</option>
          <option value="entry_level">Entry Level</option>
          <option value="junior">Junior</option>
        </select>

        <select
          value={workMode}
          onChange={(e) => { setWorkMode(e.target.value); setPage(1); }}
          className="px-3 py-2 rounded-lg border border-slate-300 text-sm"
        >
          <option value="">All Work Modes</option>
          <option value="remote">Remote</option>
          <option value="hybrid">Hybrid</option>
          <option value="on_site">On-site</option>
        </select>

        <button
          type="submit"
          className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
        >
          Search
        </button>
      </form>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
        </div>
      ) : jobs.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-sm text-slate-500">
          No vacancies match your filters.
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {jobs.map((job) => (
            <div
              key={job.id}
              className="bg-white rounded-xl border border-slate-200 p-5 flex flex-col justify-between hover:border-indigo-300 transition-colors"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <Link
                      to={`/jobs/${job.id}`}
                      className="font-semibold text-slate-900 hover:text-indigo-600"
                    >
                      {job.title}
                    </Link>
                    <p className="text-sm text-slate-600">{job.company}</p>
                  </div>
                  <button
                    onClick={() => toggleSave(job.id)}
                    className={`p-1.5 rounded-lg ${
                      savedIds.has(job.id)
                        ? 'text-indigo-600 bg-indigo-50'
                        : 'text-slate-400 hover:text-slate-600'
                    }`}
                    title="Save job"
                  >
                    <Bookmark className="w-4 h-4" />
                  </button>
                </div>

                <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-500">
                  <span className="inline-flex items-center gap-1">
                    <MapPin className="w-3.5 h-3.5" /> {job.location || job.work_mode}
                  </span>
                  <span className="inline-flex items-center gap-1 capitalize">
                    <Briefcase className="w-3.5 h-3.5" /> {job.experience_level.replace('_', ' ')}
                  </span>
                </div>

                <div className="mt-3 flex flex-wrap gap-1.5">
                  {job.skills.slice(0, 5).map((s) => (
                    <span
                      key={s.name}
                      className={`px-2 py-0.5 rounded text-xs font-medium ${
                        s.is_required
                          ? 'bg-slate-100 text-slate-800'
                          : 'bg-slate-50 text-slate-500 border border-slate-200'
                      }`}
                    >
                      {s.name}
                    </span>
                  ))}
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
                <span className="text-xs font-medium text-slate-500">
                  {job.salary_range || 'Salary not specified'}
                </span>
                <Link
                  to={`/jobs/${job.id}`}
                  className="text-xs font-semibold text-indigo-600 hover:underline"
                >
                  View Details →
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}

      {total > 12 && (
        <div className="flex justify-center gap-2">
          <button
            disabled={page === 1}
            onClick={() => setPage(page - 1)}
            className="px-3 py-1.5 rounded-lg border border-slate-200 text-sm disabled:opacity-40"
          >
            Previous
          </button>
          <span className="px-3 py-1.5 text-sm text-slate-600">Page {page}</span>
          <button
            disabled={page * 12 >= total}
            onClick={() => setPage(page + 1)}
            className="px-3 py-1.5 rounded-lg border border-slate-200 text-sm disabled:opacity-40"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
};

import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Briefcase, CheckSquare, Globe, MapPin, MessageSquare } from 'lucide-react';
import api from '../services/api';
import { Job } from '../types';

export const JobDetailPage: React.FC = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [statusMsg, setStatusMsg] = useState('');

  useEffect(() => {
    api
      .get<Job>(`/jobs/${id}`)
      .then((res) => setJob(res.data))
      .finally(() => setLoading(false));
  }, [id]);

  const handleTrack = async () => {
    if (!job) return;
    try {
      await api.post('/applications', { job_id: job.id, status: 'saved', notes: '' });
      setStatusMsg('Added to Application Tracker!');
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        'Could not add to tracker.';
      setStatusMsg(msg);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
      </div>
    );
  }

  if (!job) {
    return <div className="text-center py-20 text-slate-500">Job not found.</div>;
  }

  const required = job.skills.filter((s) => s.is_required);
  const preferred = job.skills.filter((s) => !s.is_required);

  return (
    <div className="max-w-4xl space-y-6">
      <button
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-1.5 text-sm text-slate-600 hover:text-slate-900"
      >
        <ArrowLeft className="w-4 h-4" /> Back
      </button>

      <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
          <div>
            {job.is_demo && (
              <span className="inline-block px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-600 text-xs font-medium mb-2">
                Sample Demo Vacancy
              </span>
            )}
            <h1 className="text-2xl font-bold text-slate-900">{job.title}</h1>
            <p className="text-lg text-slate-600">{job.company}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={handleTrack}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              <CheckSquare className="w-4 h-4" /> Track Application
            </button>
            <button
              onClick={() => navigate(`/interview?job_id=${job.id}`)}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-200 text-slate-700 text-sm font-medium hover:bg-slate-50"
            >
              <MessageSquare className="w-4 h-4" /> Interview Prep
            </button>
          </div>
        </div>

        {statusMsg && (
          <div className="p-3 rounded-lg bg-indigo-50 text-indigo-800 text-sm">{statusMsg}</div>
        )}

        <div className="flex flex-wrap gap-4 text-sm text-slate-600 border-y border-slate-100 py-4">
          <span className="inline-flex items-center gap-1.5">
            <MapPin className="w-4 h-4 text-slate-400" /> {job.location} ({job.work_mode})
          </span>
          <span className="inline-flex items-center gap-1.5 capitalize">
            <Briefcase className="w-4 h-4 text-slate-400" /> {job.experience_level.replace('_', ' ')}
          </span>
          <span className="inline-flex items-center gap-1.5">
            <Globe className="w-4 h-4 text-slate-400" /> {job.required_languages.join(', ') || 'English'}
          </span>
          {job.salary_range && <span className="font-medium text-slate-900">{job.salary_range}</span>}
        </div>

        <div>
          <h2 className="font-semibold text-slate-900 mb-2">Description</h2>
          <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">{job.description}</p>
        </div>

        <div className="grid sm:grid-cols-2 gap-6">
          <div>
            <h3 className="text-sm font-semibold text-slate-900 mb-2">Required Skills</h3>
            <div className="flex flex-wrap gap-1.5">
              {required.map((s) => (
                <span key={s.name} className="px-2.5 py-1 rounded-md bg-indigo-50 text-indigo-700 text-xs font-medium">
                  {s.name}
                </span>
              ))}
            </div>
          </div>
          <div>
            <h3 className="text-sm font-semibold text-slate-900 mb-2">Preferred Skills</h3>
            <div className="flex flex-wrap gap-1.5">
              {preferred.map((s) => (
                <span key={s.name} className="px-2.5 py-1 rounded-md bg-slate-100 text-slate-700 text-xs font-medium">
                  {s.name}
                </span>
              ))}
            </div>
          </div>
        </div>

        <p className="text-xs text-slate-400">Source: {job.source}</p>
      </div>
    </div>
  );
};

import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Trash2 } from 'lucide-react';
import api from '../services/api';
import { ApplicationItem } from '../types';

const STATUSES: ApplicationItem['status'][] = ['saved', 'applied', 'interview', 'offer', 'rejected'];

export const ApplicationsPage: React.FC = () => {
  const [apps, setApps] = useState<ApplicationItem[]>([]);
  const [filterStatus, setFilterStatus] = useState('');
  const [loading, setLoading] = useState(true);

  const loadApps = async () => {
    setLoading(true);
    try {
      const params = filterStatus ? { status: filterStatus } : {};
      const res = await api.get<ApplicationItem[]>('/applications', { params });
      setApps(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadApps();
  }, [filterStatus]);

  const updateStatus = async (id: number, status: ApplicationItem['status']) => {
    await api.patch(`/applications/${id}`, { status });
    await loadApps();
  };

  const updateNotes = async (id: number, notes: string) => {
    await api.patch(`/applications/${id}`, { notes });
  };

  const removeApp = async (id: number) => {
    await api.delete(`/applications/${id}`);
    await loadApps();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Application Tracker</h1>
          <p className="text-sm text-slate-500 mt-1">
            Track your internship and junior developer applications from Saved to Offer.
          </p>
        </div>

        <select
          value={filterStatus}
          onChange={(e) => setFilterStatus(e.target.value)}
          className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
        >
          <option value="">All Statuses</option>
          {STATUSES.map((s) => (
            <option key={s} value={s} className="capitalize">
              {s}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
        </div>
      ) : apps.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center space-y-3">
          <p className="text-sm text-slate-500">No tracked applications yet.</p>
          <Link
            to="/jobs"
            className="inline-block px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium"
          >
            Browse Jobs to Track
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {apps.map((app) => (
            <div key={app.id} className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <Link
                    to={`/jobs/${app.job_id}`}
                    className="font-semibold text-slate-900 hover:text-indigo-600"
                  >
                    {app.job_title}
                  </Link>
                  <p className="text-sm text-slate-500">{app.company}</p>
                </div>

                <div className="flex items-center gap-2">
                  <select
                    value={app.status}
                    onChange={(e) =>
                      updateStatus(app.id, e.target.value as ApplicationItem['status'])
                    }
                    className="px-3 py-1.5 rounded-lg border border-slate-300 text-xs font-semibold capitalize bg-slate-50"
                  >
                    {STATUSES.map((s) => (
                      <option key={s} value={s}>
                        {s}
                      </option>
                    ))}
                  </select>
                  <button
                    onClick={() => removeApp(app.id)}
                    className="p-1.5 text-slate-400 hover:text-rose-600"
                    title="Delete application"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <input
                type="text"
                defaultValue={app.notes}
                onBlur={(e) => updateNotes(app.id, e.target.value)}
                placeholder="Add personal notes (e.g. recruiter name, interview date)..."
                className="w-full px-3 py-2 rounded-lg border border-slate-200 text-xs text-slate-700"
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Code2, MessageSquare } from 'lucide-react';
import api from '../services/api';
import { InterviewPrep, Job, JobListResponse } from '../types';

export const InterviewPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<string>(searchParams.get('job_id') || '');
  const [prep, setPrep] = useState<InterviewPrep | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get<JobListResponse>('/jobs', { params: { per_page: 50 } }).then((res) => {
      setJobs(res.data.jobs);
      if (!selectedJobId && res.data.jobs.length > 0) {
        setSelectedJobId(String(res.data.jobs[0].id));
      }
    });
  }, []);

  useEffect(() => {
    if (!selectedJobId) return;
    setLoading(true);
    api
      .post<InterviewPrep>('/interview/prepare', null, { params: { job_id: selectedJobId } })
      .then((res) => setPrep(res.data))
      .finally(() => setLoading(false));
  }, [selectedJobId]);

  return (
    <div className="max-w-4xl space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Interview Preparation</h1>
          <p className="text-sm text-slate-500 mt-1">
            Tailored technical questions, HR prompts, and coding exercises for your target vacancy.
          </p>
        </div>

        <select
          value={selectedJobId}
          onChange={(e) => setSelectedJobId(e.target.value)}
          className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
        >
          {jobs.map((j) => (
            <option key={j.id} value={j.id}>
              {j.title} — {j.company}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
        </div>
      ) : prep ? (
        <div className="space-y-6">
          <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
            <h2 className="font-semibold text-slate-900 flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-indigo-600" /> Technical Questions
            </h2>
            <div className="space-y-3">
              {prep.technical_questions.map((item, idx) => (
                <div key={idx} className="p-4 rounded-lg bg-slate-50 border border-slate-100 space-y-1">
                  <span className="text-xs font-semibold text-indigo-600">{item.category}</span>
                  <p className="font-medium text-sm text-slate-900">{item.question}</p>
                  <p className="text-xs text-slate-600">Example answer structure: {item.answer_hint}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
            <h2 className="font-semibold text-slate-900">HR & Behavioral Questions</h2>
            <div className="space-y-3">
              {prep.hr_questions.map((item, idx) => (
                <div key={idx} className="p-4 rounded-lg bg-slate-50 border border-slate-100 space-y-1">
                  <p className="font-medium text-sm text-slate-900">{item.q}</p>
                  <p className="text-xs text-slate-600">Tip: {item.hint}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-3">
              <h2 className="font-semibold text-slate-900 flex items-center gap-2">
                <Code2 className="w-5 h-5 text-indigo-600" /> Practical Exercises
              </h2>
              <div className="space-y-2.5">
                {prep.practical_exercises.map((ex, idx) => (
                  <div key={idx} className="p-3 rounded-lg border border-slate-100 text-sm">
                    <span className="text-xs font-semibold text-indigo-600">{ex.skill}</span>
                    <p className="text-slate-700 mt-0.5">{ex.exercise}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-3">
              <h2 className="font-semibold text-slate-900">Topics to Revise</h2>
              <ul className="list-disc pl-5 text-sm text-slate-700 space-y-1.5">
                {prep.topics_to_revise.map((topic, idx) => (
                  <li key={idx}>{topic}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};

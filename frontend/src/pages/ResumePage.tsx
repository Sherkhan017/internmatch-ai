import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, CheckCircle2, FileText, Sparkles, Trash2, Upload, Wand2 } from 'lucide-react';
import api from '../services/api';
import { Resume, ResumeAnalysis } from '../types';

interface ImprovementResponse {
  structure_score: number;
  suggestions: { type: string; severity: string; original: string; issue: string; suggestion: string }[];
  tips: string[];
}

export const ResumePage: React.FC = () => {
  const navigate = useNavigate();
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<ResumeAnalysis | null>(null);
  const [improvements, setImprovements] = useState<ImprovementResponse | null>(null);
  const [uploading, setUploading] = useState(false);
  const [analyzingId, setAnalyzingId] = useState<number | null>(null);
  const [matchingId, setMatchingId] = useState<number | null>(null);
  const [error, setError] = useState('');

  const loadResumes = async () => {
    const res = await api.get<Resume[]>('/resumes');
    setResumes(res.data);
  };

  useEffect(() => {
    loadResumes();
  }, []);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError('');
    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await api.post<Resume>('/resumes/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      await loadResumes();
      await handleAnalyze(res.data.id);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        'Upload failed.';
      setError(msg);
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleAnalyze = async (id: number) => {
    setError('');
    setAnalyzingId(id);
    try {
      const res = await api.post<ResumeAnalysis>(`/resumes/${id}/analyze`);
      setSelectedAnalysis(res.data);
      const imp = await api.get<ImprovementResponse>(`/resumes/${id}/improvements`);
      setImprovements(imp.data);
      await loadResumes();
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        'Analysis failed.';
      setError(msg);
    } finally {
      setAnalyzingId(null);
    }
  };

  const handleRunMatching = async (resumeId: number) => {
    setMatchingId(resumeId);
    setError('');
    try {
      await api.post('/matching/analyze', { resume_id: resumeId });
      navigate('/matching');
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        'Matching failed.';
      setError(msg);
    } finally {
      setMatchingId(null);
    }
  };

  const handleDelete = async (id: number) => {
    await api.delete(`/resumes/${id}`);
    await loadResumes();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Resume Upload & AI Analysis</h1>
        <p className="text-sm text-slate-500 mt-1">
          Upload your CV in PDF or DOCX. Files are stored privately and never exposed publicly.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-sm text-rose-700 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" /> {error}
        </div>
      )}

      {/* Upload Box */}
      <label className="block bg-white border-2 border-dashed border-slate-300 rounded-2xl p-8 text-center cursor-pointer hover:border-indigo-500 transition-colors">
        <input
          type="file"
          accept=".pdf,.docx"
          onChange={handleUpload}
          disabled={uploading}
          className="hidden"
        />
        <Upload className="w-8 h-8 text-indigo-600 mx-auto mb-3" />
        <p className="font-medium text-slate-900">
          {uploading ? 'Uploading and analyzing...' : 'Click to upload your CV (.pdf or .docx)'}
        </p>
        <p className="text-xs text-slate-500 mt-1">Maximum file size: 10 MB</p>
      </label>

      {/* Uploaded Resumes List */}
      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        <div className="px-6 py-4">
          <h2 className="font-semibold text-slate-900">Your Uploaded CVs</h2>
        </div>
        {resumes.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">No CVs uploaded yet.</div>
        ) : (
          resumes.map((r) => (
            <div key={r.id} className="px-6 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <FileText className="w-5 h-5 text-indigo-600 shrink-0" />
                <div>
                  <p className="font-medium text-slate-900 text-sm">{r.filename}</p>
                  <p className="text-xs text-slate-500">
                    {r.file_type.toUpperCase()} • Status: <span className="font-medium">{r.status}</span>
                  </p>
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <button
                  onClick={() => handleAnalyze(r.id)}
                  disabled={analyzingId === r.id}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  {analyzingId === r.id ? 'Analyzing...' : 'Analyze / View'}
                </button>
                {r.status === 'analyzed' && (
                  <button
                    onClick={() => handleRunMatching(r.id)}
                    disabled={matchingId === r.id}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 text-white text-xs font-medium hover:bg-indigo-700"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    {matchingId === r.id ? 'Matching...' : 'Match Jobs'}
                  </button>
                )}
                <button
                  onClick={() => handleDelete(r.id)}
                  className="p-1.5 text-slate-400 hover:text-rose-600"
                  title="Delete"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Extracted Analysis + CV Improvements */}
      {selectedAnalysis && (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
            <h2 className="font-semibold text-slate-900 flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-600" /> Extracted Profile
            </h2>
            <div className="text-sm space-y-2">
              <p><span className="font-medium text-slate-600">Name:</span> {selectedAnalysis.full_name || 'Not detected'}</p>
              <p><span className="font-medium text-slate-600">Education:</span> {selectedAnalysis.education || 'Not detected'}</p>
              <p><span className="font-medium text-slate-600">Experience Level:</span> {selectedAnalysis.experience_level}</p>
              <p><span className="font-medium text-slate-600">Languages:</span> {selectedAnalysis.languages.join(', ') || 'Not detected'}</p>
            </div>
            <div>
              <p className="text-sm font-medium text-slate-600 mb-2">Extracted Skills ({selectedAnalysis.skills.length})</p>
              <div className="flex flex-wrap gap-1.5">
                {selectedAnalysis.skills.map((s) => (
                  <span key={s} className="px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 text-xs font-medium">
                    {s}
                  </span>
                ))}
              </div>
            </div>
            {selectedAnalysis.confidence_notes.length > 0 && (
              <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-800 space-y-1">
                <p className="font-semibold">Confidence & Transparency Notes:</p>
                {selectedAnalysis.confidence_notes.map((n, i) => (
                  <p key={i}>• {n}</p>
                ))}
              </div>
            )}
          </div>

          {improvements && (
            <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold text-slate-900 flex items-center gap-2">
                  <Wand2 className="w-5 h-5 text-indigo-600" /> CV Improvement Suggestions
                </h2>
                <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700">
                  Structure: {improvements.structure_score}/100
                </span>
              </div>
              <div className="space-y-3">
                {improvements.suggestions.map((s, idx) => (
                  <div key={idx} className="p-3 rounded-lg border border-slate-100 bg-slate-50 text-sm space-y-1">
                    <p className="font-medium text-slate-900">{s.issue}</p>
                    {s.original && (
                      <p className="text-xs text-rose-600 line-through">Original: &ldquo;{s.original}&rdquo;</p>
                    )}
                    <p className="text-xs text-emerald-700">Suggestion: {s.suggestion}</p>
                  </div>
                ))}
              </div>
              <div className="pt-2 border-t border-slate-100">
                <p className="text-xs font-semibold text-slate-500 uppercase mb-2">General Tips</p>
                <ul className="text-xs text-slate-600 space-y-1 list-disc pl-4">
                  {improvements.tips.map((tip, i) => (
                    <li key={i}>{tip}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

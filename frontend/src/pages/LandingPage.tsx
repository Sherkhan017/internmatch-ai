import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Briefcase, Compass, FileText, Sparkles, Target } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

export const LandingPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-white text-slate-900">
      <header className="border-b border-slate-100">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5 font-bold text-lg">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 text-white flex items-center justify-center">
              <Sparkles className="w-4 h-4" />
            </div>
            InternMatch AI
          </div>
          <div className="flex items-center gap-3">
            {user ? (
              <Link
                to="/dashboard"
                className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
              >
                Go to Dashboard
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 text-sm font-medium text-slate-600 hover:text-slate-900"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
                >
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-20">
        <div className="max-w-3xl">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-indigo-50 text-indigo-700 text-xs font-semibold mb-6">
            <Sparkles className="w-3.5 h-3.5" /> Built for CS & Software Engineering Students
          </span>
          <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 leading-tight">
            Find IT internships you actually match — and see what to learn next.
          </h1>
          <p className="mt-6 text-lg text-slate-600 leading-relaxed">
            Upload your CV in PDF or DOCX. InternMatch AI extracts your skills, compares your profile
            against real-world internship and junior roles using multilingual semantic embeddings, and
            builds a transparent match score, skill gap analysis, and weekly learning roadmap.
          </p>
          <div className="mt-8 flex flex-wrap gap-4">
            <Link
              to={user ? '/dashboard' : '/register'}
              className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors"
            >
              Start Analyzing Your CV <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/login"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-xl border border-slate-200 text-slate-700 font-medium hover:bg-slate-50 transition-colors"
            >
              Sign In
            </Link>
          </div>
        </div>

        <div className="mt-20 grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            {
              icon: FileText,
              title: 'CV Parsing & Review',
              desc: 'Extracts skills, education, languages, and projects from PDF/DOCX without inventing facts.',
            },
            {
              icon: Sparkles,
              title: 'Explainable AI Matching',
              desc: 'Combines skill overlap (40%), E5 semantic similarity (30%), experience, location & language.',
            },
            {
              icon: Target,
              title: 'Skill Gap & Roadmap',
              desc: 'Identifies missing required skills and generates a practical week-by-week study plan.',
            },
            {
              icon: Briefcase,
              title: 'Tracker & Interview Prep',
              desc: 'Track applications from Saved to Offer and practice tailored technical & HR questions.',
            },
          ].map((f) => {
            const Icon = f.icon;
            return (
              <div key={f.title} className="p-6 rounded-2xl border border-slate-200 bg-slate-50/50">
                <div className="w-10 h-10 rounded-lg bg-indigo-100 text-indigo-600 flex items-center justify-center mb-4">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-semibold text-slate-900">{f.title}</h3>
                <p className="mt-2 text-sm text-slate-600 leading-relaxed">{f.desc}</p>
              </div>
            );
          })}
        </div>
      </main>
    </div>
  );
};

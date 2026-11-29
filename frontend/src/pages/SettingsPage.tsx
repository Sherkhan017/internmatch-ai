import React from 'react';
import { Globe, Shield } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useI18n } from '../contexts/I18nContext';

export const SettingsPage: React.FC = () => {
  const { user } = useAuth();
  const { lang, setLang } = useI18n();

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Settings</h1>
        <p className="text-sm text-slate-500 mt-1">Manage your interface language and privacy info.</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
        <h2 className="font-semibold text-slate-900 flex items-center gap-2">
          <Globe className="w-4 h-4 text-indigo-600" /> Interface Language
        </h2>
        <div className="flex gap-3">
          <button
            onClick={() => setLang('en')}
            className={`px-4 py-2 rounded-lg text-sm font-medium border ${
              lang === 'en'
                ? 'bg-indigo-600 text-white border-indigo-600'
                : 'bg-white text-slate-700 border-slate-200'
            }`}
          >
            English
          </button>
          <button
            onClick={() => setLang('ru')}
            className={`px-4 py-2 rounded-lg text-sm font-medium border ${
              lang === 'ru'
                ? 'bg-indigo-600 text-white border-indigo-600'
                : 'bg-white text-slate-700 border-slate-200'
            }`}
          >
            Русский
          </button>
        </div>
        <p className="text-xs text-slate-500">
          Kazakh (Қазақша) can be added directly by extending the translation dictionary in I18nContext.
        </p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-2">
        <h2 className="font-semibold text-slate-900 flex items-center gap-2">
          <Shield className="w-4 h-4 text-emerald-600" /> Account & Data Privacy
        </h2>
        <p className="text-sm text-slate-600">Signed in as: {user?.email}</p>
        <p className="text-xs text-slate-500 leading-relaxed">
          Your uploaded CVs are stored privately on the server and are never exposed via public URLs.
          Deleting a CV removes both the database record and the stored file from disk.
        </p>
      </div>
    </div>
  );
};

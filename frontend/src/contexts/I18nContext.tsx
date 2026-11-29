import React, { createContext, useContext, useState } from 'react';

export type Language = 'en' | 'ru';

const translations: Record<Language, Record<string, string>> = {
  en: {
    appName: 'InternMatch AI',
    dashboard: 'Dashboard',
    profile: 'My Profile',
    resumes: 'Resume Analysis',
    jobs: 'Job Search',
    matching: 'Matching Results',
    skillGap: 'Skill Gap',
    roadmap: 'Learning Roadmap',
    interview: 'Interview Prep',
    applications: 'Applications',
    settings: 'Settings',
    logout: 'Log Out',
    login: 'Sign In',
    register: 'Create Account',
    welcome: 'Welcome back',
    analyzedJobs: 'Analyzed Vacancies',
    bestMatch: 'Best Match Score',
    avgMatch: 'Average Match',
    savedJobs: 'Saved Jobs',
    submittedApps: 'Applications',
    upcomingInterviews: 'Upcoming Interviews',
    uploadCv: 'Upload CV (PDF or DOCX)',
    runMatching: 'Run AI Matching',
    demoNotice: 'Demo vacancies are labeled as sample data for portfolio & testing.',
  },
  ru: {
    appName: 'InternMatch AI',
    dashboard: 'Дашборд',
    profile: 'Мой профиль',
    resumes: 'Анализ резюме',
    jobs: 'Поиск вакансий',
    matching: 'Результаты матчинга',
    skillGap: 'Пробелы в навыках',
    roadmap: 'План обучения',
    interview: 'Подготовка к интервью',
    applications: 'Трекер откликов',
    settings: 'Настройки',
    logout: 'Выйти',
    login: 'Войти',
    register: 'Регистрация',
    welcome: 'С возвращением',
    analyzedJobs: 'Проанализировано вакансий',
    bestMatch: 'Лучший Match Score',
    avgMatch: 'Средний Match Score',
    savedJobs: 'Сохранённые вакансии',
    submittedApps: 'Отклики',
    upcomingInterviews: 'Предстоящие интервью',
    uploadCv: 'Загрузить резюме (PDF или DOCX)',
    runMatching: 'Запустить AI-матчинг',
    demoNotice: 'Демо-вакансии помечены как тестовые данные для портфолио.',
  },
};

interface I18nContextType {
  lang: Language;
  setLang: (lang: Language) => void;
  t: (key: string) => string;
}

const I18nContext = createContext<I18nContextType | undefined>(undefined);

export const I18nProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [lang, setLangState] = useState<Language>(
    () => (localStorage.getItem('lang') as Language) || 'en'
  );

  const setLang = (newLang: Language) => {
    localStorage.setItem('lang', newLang);
    setLangState(newLang);
  };

  const t = (key: string) => translations[lang][key] || translations.en[key] || key;

  return (
    <I18nContext.Provider value={{ lang, setLang, t }}>
      {children}
    </I18nContext.Provider>
  );
};

export const useI18n = () => {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error('useI18n must be used within I18nProvider');
  return ctx;
};

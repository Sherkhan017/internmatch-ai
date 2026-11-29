import React from 'react';

export const ScoreBadge: React.FC<{ score: number; size?: 'sm' | 'lg' }> = ({
  score,
  size = 'sm',
}) => {
  const color =
    score >= 75
      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
      : score >= 55
      ? 'bg-amber-50 text-amber-700 border-amber-200'
      : 'bg-rose-50 text-rose-700 border-rose-200';

  if (size === 'lg') {
    return (
      <div
        className={`inline-flex items-center justify-center px-4 py-2 rounded-xl border font-bold text-2xl ${color}`}
      >
        {Math.round(score)}%
      </div>
    );
  }

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${color}`}
    >
      {Math.round(score)}% Match
    </span>
  );
};

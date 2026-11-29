import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { CheckCircle2, Circle, Compass } from 'lucide-react';
import api from '../services/api';
import { Roadmap } from '../types';

export const RoadmapPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const matchId = searchParams.get('match_id');
  const [roadmaps, setRoadmaps] = useState<Roadmap[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const loadRoadmaps = async () => {
    const res = await api.get<Roadmap[]>('/skills/roadmaps');
    setRoadmaps(res.data);
  };

  useEffect(() => {
    const init = async () => {
      setLoading(true);
      try {
        if (matchId) {
          setGenerating(true);
          await api.post('/skills/roadmap', null, { params: { match_id: matchId } });
        }
        await loadRoadmaps();
      } finally {
        setGenerating(false);
        setLoading(false);
      }
    };
    init();
  }, [matchId]);

  const toggleTask = async (taskId?: number) => {
    if (!taskId) return;
    await api.patch(`/skills/roadmap-tasks/${taskId}`);
    await loadRoadmaps();
  };

  if (loading || generating) {
    return (
      <div className="flex justify-center py-20">
        <div className="animate-spin rounded-full h-8 w-8 border-2 border-indigo-600 border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Personalized Learning Roadmaps</h1>
        <p className="text-sm text-slate-500 mt-1">
          Practical week-by-week study plans built directly from your missing job skills.
        </p>
      </div>

      {roadmaps.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-sm text-slate-500">
          No learning roadmaps generated yet. Open Matching Results or Skill Gap Analysis to generate one.
        </div>
      ) : (
        roadmaps.map((rm) => {
          const completed = rm.tasks.filter((t) => t.is_completed).length;
          const pct = rm.tasks.length > 0 ? Math.round((completed / rm.tasks.length) * 100) : 0;

          return (
            <div key={rm.id} className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                  <Compass className="w-5 h-5 text-indigo-600" /> {rm.target_role} ({rm.total_weeks} weeks)
                </h2>
                <span className="text-xs font-semibold text-indigo-700 bg-indigo-50 px-3 py-1 rounded-full">
                  {completed}/{rm.tasks.length} tasks completed ({pct}%)
                </span>
              </div>

              <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                <div className="h-full bg-indigo-600 transition-all" style={{ width: `${pct}%` }} />
              </div>

              <div className="space-y-3">
                {rm.tasks.map((task) => (
                  <button
                    key={task.id || `${task.week_number}-${task.title}`}
                    onClick={() => toggleTask(task.id)}
                    className="w-full text-left p-4 rounded-xl border border-slate-200 hover:border-indigo-300 flex items-start gap-3 transition-colors"
                  >
                    {task.is_completed ? (
                      <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
                    ) : (
                      <Circle className="w-5 h-5 text-slate-300 shrink-0 mt-0.5" />
                    )}
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-indigo-600">
                          Week {task.week_number}
                        </span>
                        <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-600">
                          {task.skill_name}
                        </span>
                      </div>
                      <p
                        className={`font-medium text-sm mt-1 ${
                          task.is_completed ? 'line-through text-slate-400' : 'text-slate-900'
                        }`}
                      >
                        {task.title}
                      </p>
                      <p className="text-xs text-slate-600 mt-1">{task.description}</p>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          );
        })
      )}
    </div>
  );
};

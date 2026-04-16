import { useEffect, useState } from 'react';
import { Star } from 'lucide-react';
import api from '../lib/api';

interface NotationStats {
  total_notations: number;
  note_moyenne: number;
}

export default function Notations() {
  const [stats, setStats] = useState<NotationStats | null>(null);

  useEffect(() => {
    api.get('/notations/stats').then((r) => setStats(r.data));
  }, []);

  const stars = stats?.note_moyenne ? Math.round(stats.note_moyenne) : 0;

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900">Notations</h1>
        <p className="text-sm text-slate-400 mt-1">Evaluations anonymes des consultations</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-100 p-8 text-center shadow-sm">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-amber-50 to-amber-100 flex items-center justify-center mx-auto mb-5">
            <Star size={28} className="text-amber-500" />
          </div>
          <p className="text-5xl font-extrabold text-slate-900 mb-1">
            {stats?.note_moyenne ?? '-'}<span className="text-xl text-slate-300 font-normal">/5</span>
          </p>
          <div className="flex justify-center gap-1 my-3">
            {[1, 2, 3, 4, 5].map((i) => (
              <Star key={i} size={18} className={i <= stars ? 'text-amber-400 fill-amber-400' : 'text-slate-200'} />
            ))}
          </div>
          <p className="text-sm text-slate-400">Note moyenne</p>
        </div>
        <div className="bg-white rounded-2xl border border-slate-100 p-8 text-center shadow-sm">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center mx-auto mb-5">
            <span className="text-2xl font-extrabold text-primary">#</span>
          </div>
          <p className="text-5xl font-extrabold text-slate-900 mb-1">{stats?.total_notations ?? 0}</p>
          <p className="text-sm text-slate-400 mt-3">Evaluations recues</p>
        </div>
      </div>

      <div className="mt-6 bg-gradient-to-r from-primary-50 to-emerald-50 rounded-2xl border border-primary-100 p-6">
        <p className="text-sm text-primary-dark leading-relaxed">
          Les patients evaluent anonymement leurs consultations via l'application mobile.
          Ces donnees vous aident a ameliorer la qualite de votre suivi.
        </p>
      </div>
    </div>
  );
}

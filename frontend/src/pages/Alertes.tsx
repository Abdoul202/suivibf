import { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle, Eye, Clock } from 'lucide-react';
import api from '../lib/api';

interface Alerte {
  id: number;
  patient_id: number;
  niveau: string;
  contenu: string;
  statut: string;
  created_at: string;
}

const niveauConfig: Record<string, { color: string; bg: string; icon: string }> = {
  info: { color: 'text-blue-600', bg: 'bg-blue-50 border-blue-100', icon: 'bg-blue-100' },
  urgent: { color: 'text-amber-600', bg: 'bg-amber-50 border-amber-100', icon: 'bg-amber-100' },
  critique: { color: 'text-red-600', bg: 'bg-red-50 border-red-100', icon: 'bg-red-100' },
};

export default function Alertes() {
  const [alertes, setAlertes] = useState<Alerte[]>([]);
  const [filter, setFilter] = useState('');

  const fetchAlertes = () => {
    api.get('/alertes/', { params: filter ? { statut: filter } : {} })
      .then((r) => setAlertes(r.data));
  };

  useEffect(() => { fetchAlertes(); }, [filter]);

  const updateStatut = async (id: number, statut: string) => {
    await api.patch(`/alertes/${id}`, { statut });
    fetchAlertes();
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900">Alertes</h1>
        <p className="text-sm text-slate-400 mt-1">Signalements de complications post-consultation</p>
      </div>

      <div className="flex gap-2 mb-5 flex-wrap">
        {['', 'en_attente', 'vue', 'en_cours', 'traitee'].map((s) => (
          <button key={s} onClick={() => setFilter(s)}
            className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all duration-200 ${
              filter === s
                ? 'bg-primary text-white shadow-md shadow-primary/20'
                : 'bg-white border border-slate-200 text-slate-500 hover:border-primary/30 hover:text-primary'
            }`}>
            {s ? s.replace('_', ' ').replace(/^\w/, (c) => c.toUpperCase()) : 'Toutes'}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {alertes.length === 0 ? (
          <div className="text-center py-16 text-slate-300">
            <AlertTriangle size={40} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">Aucune alerte</p>
          </div>
        ) : (
          alertes.map((a) => {
            const cfg = niveauConfig[a.niveau] || niveauConfig.info;
            return (
              <div key={a.id} className={`rounded-2xl border p-5 shadow-sm ${cfg.bg}`}>
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-4">
                    <div className={`w-10 h-10 rounded-xl ${cfg.icon} flex items-center justify-center shrink-0`}>
                      <AlertTriangle size={18} className={cfg.color} />
                    </div>
                    <div>
                      <div className="flex items-center gap-2 mb-1.5">
                        <span className={`text-[11px] font-bold uppercase tracking-wide ${cfg.color}`}>{a.niveau}</span>
                        <span className="text-[11px] text-slate-400">Patient #{a.patient_id}</span>
                      </div>
                      <p className="text-sm text-slate-800 leading-relaxed">{a.contenu}</p>
                      <p className="text-xs text-slate-400 mt-2">
                        {new Date(a.created_at).toLocaleString('fr-FR')}
                      </p>
                    </div>
                  </div>
                  {a.statut !== 'traitee' && (
                    <div className="flex gap-2 shrink-0">
                      {a.statut === 'en_attente' && (
                        <button onClick={() => updateStatut(a.id, 'vue')}
                          className="p-2.5 rounded-xl bg-white/80 hover:bg-white shadow-sm hover:shadow transition-all" title="Marquer comme vue">
                          <Eye size={15} className="text-slate-500" />
                        </button>
                      )}
                      {(a.statut === 'vue' || a.statut === 'en_attente') && (
                        <button onClick={() => updateStatut(a.id, 'en_cours')}
                          className="p-2.5 rounded-xl bg-white/80 hover:bg-white shadow-sm hover:shadow transition-all" title="Prendre en charge">
                          <Clock size={15} className="text-amber-500" />
                        </button>
                      )}
                      <button onClick={() => updateStatut(a.id, 'traitee')}
                        className="p-2.5 rounded-xl bg-white/80 hover:bg-white shadow-sm hover:shadow transition-all" title="Traitee">
                        <CheckCircle size={15} className="text-emerald-500" />
                      </button>
                    </div>
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

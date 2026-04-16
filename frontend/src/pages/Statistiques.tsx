import { useEffect, useState } from 'react';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { Download } from 'lucide-react';
import api from '../lib/api';

interface MedecinStats {
  rdv_mensuel: { mois: string; total: number; effectues: number; rates: number; taux_presence: number }[];
  alertes_mensuel: { mois: string; count: number }[];
  questionnaires: { total: number; remplis: number; taux_reponse: number };
  delai_moyen_reponse_alertes_heures: number | null;
}

export default function Statistiques() {
  const [stats, setStats] = useState<MedecinStats | null>(null);

  useEffect(() => {
    api.get('/statistiques/medecin').then((r) => setStats(r.data)).catch(() => {});
  }, []);

  const exportCSV = (type: string) => {
    const token = localStorage.getItem('token');
    window.open(`/api/export/${type}?token=${token}`, '_blank');
  };

  if (!stats) {
    return (
      <div className="flex justify-center py-16">
        <div className="animate-spin h-8 w-8 border-3 border-primary border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Statistiques</h1>
          <p className="text-sm text-slate-400 mt-1">Analyse de votre activite de suivi</p>
        </div>
        <div className="flex gap-2">
          {['patients', 'rendezvous', 'questionnaires'].map((t) => (
            <button key={t} onClick={() => exportCSV(t)}
              className="flex items-center gap-1.5 px-3 py-2 bg-white border border-slate-200 rounded-xl text-xs font-medium text-slate-600 hover:border-primary/30 hover:text-primary transition-all">
              <Download size={13} />
              {t.charAt(0).toUpperCase() + t.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* KPI cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-8">
        <div className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm">
          <p className="text-xs text-slate-400 font-medium uppercase tracking-wider mb-2">Taux reponse questionnaires</p>
          <p className="text-3xl font-extrabold text-slate-900">{stats.questionnaires.taux_reponse}%</p>
          <p className="text-xs text-slate-400 mt-1">{stats.questionnaires.remplis}/{stats.questionnaires.total} remplis</p>
        </div>
        <div className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm">
          <p className="text-xs text-slate-400 font-medium uppercase tracking-wider mb-2">Delai moyen reponse alertes</p>
          <p className="text-3xl font-extrabold text-slate-900">
            {stats.delai_moyen_reponse_alertes_heures ? `${stats.delai_moyen_reponse_alertes_heures}h` : '-'}
          </p>
          <p className="text-xs text-slate-400 mt-1">Objectif : &lt; 2h</p>
        </div>
        <div className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm">
          <p className="text-xs text-slate-400 font-medium uppercase tracking-wider mb-2">Taux presence moyen</p>
          <p className="text-3xl font-extrabold text-slate-900">
            {stats.rdv_mensuel.length > 0
              ? `${Math.round(stats.rdv_mensuel.reduce((s, m) => s + m.taux_presence, 0) / stats.rdv_mensuel.length)}%`
              : '-'}
          </p>
          <p className="text-xs text-slate-400 mt-1">Sur 6 mois</p>
        </div>
      </div>

      {/* RDV chart */}
      <div className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm mb-6">
        <h3 className="text-sm font-semibold text-slate-700 mb-4">Rendez-vous par mois</h3>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={stats.rdv_mensuel}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="mois" tick={{ fontSize: 12 }} stroke="#94a3b8" />
            <YAxis tick={{ fontSize: 12 }} stroke="#94a3b8" />
            <Tooltip />
            <Legend />
            <Bar dataKey="effectues" name="Effectues" fill="#10B981" radius={[4, 4, 0, 0]} />
            <Bar dataKey="rates" name="Rates" fill="#EF4444" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Alertes chart */}
      <div className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm">
        <h3 className="text-sm font-semibold text-slate-700 mb-4">Alertes par mois</h3>
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={stats.alertes_mensuel}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="mois" tick={{ fontSize: 12 }} stroke="#94a3b8" />
            <YAxis tick={{ fontSize: 12 }} stroke="#94a3b8" />
            <Tooltip />
            <Line type="monotone" dataKey="count" name="Alertes" stroke="#F59E0B" strokeWidth={2} dot={{ r: 4 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

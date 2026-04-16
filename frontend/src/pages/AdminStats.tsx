import { useEffect, useState } from 'react';
import { Users, UserCog, TrendingUp, AlertTriangle } from 'lucide-react';
import StatCard from '../components/StatCard';
import api from '../lib/api';

interface MedecinStat {
  id: number;
  nom: string;
  specialite: string;
  patients: number;
  rdv_mois: number;
  taux_presence: number;
}

interface AdminStatsData {
  patients_total: number;
  medecins_actifs: number;
  taux_retour_global: number;
  alertes_critiques_non_traitees: number;
  medecins: MedecinStat[];
}

export default function AdminStats() {
  const [stats, setStats] = useState<AdminStatsData | null>(null);

  useEffect(() => {
    api.get('/statistiques/admin').then((r) => setStats(r.data)).catch(() => {});
  }, []);

  if (!stats) {
    return (
      <div className="flex justify-center py-16">
        <div className="animate-spin h-8 w-8 border-3 border-primary border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900">Statistiques etablissement</h1>
        <p className="text-sm text-slate-400 mt-1">Vue d'ensemble de l'utilisation de SuiviBF</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5 mb-8">
        <StatCard label="Patients total" value={stats.patients_total} icon={Users} color="text-primary" bgColor="bg-primary-50" />
        <StatCard label="Medecins actifs" value={stats.medecins_actifs} icon={UserCog} color="text-blue-600" bgColor="bg-blue-50" />
        <StatCard label="Taux retour RDV" value={`${stats.taux_retour_global}%`} icon={TrendingUp} color="text-emerald-600" bgColor="bg-emerald-50" />
        <StatCard
          label="Alertes critiques"
          value={stats.alertes_critiques_non_traitees}
          icon={AlertTriangle}
          color={stats.alertes_critiques_non_traitees > 0 ? 'text-red-500' : 'text-slate-400'}
          bgColor={stats.alertes_critiques_non_traitees > 0 ? 'bg-red-50' : 'bg-slate-50'}
        />
      </div>

      <div className="bg-white rounded-2xl border border-slate-100 overflow-hidden shadow-sm">
        <div className="px-6 py-4 border-b border-slate-50">
          <h3 className="text-sm font-semibold text-slate-700">Performance par medecin (30 derniers jours)</h3>
        </div>
        <table className="w-full">
          <thead className="bg-slate-50/50">
            <tr>
              <th className="text-left px-6 py-3 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Medecin</th>
              <th className="text-left px-6 py-3 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Specialite</th>
              <th className="text-center px-6 py-3 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Patients</th>
              <th className="text-center px-6 py-3 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">RDV/mois</th>
              <th className="text-center px-6 py-3 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Taux presence</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-50">
            {stats.medecins.length === 0 ? (
              <tr><td colSpan={5} className="text-center py-8 text-sm text-slate-300">Aucun medecin</td></tr>
            ) : (
              stats.medecins.map((m) => (
                <tr key={m.id} className="hover:bg-primary-50/20 transition-colors">
                  <td className="px-6 py-3.5 text-sm font-medium text-slate-900">{m.nom}</td>
                  <td className="px-6 py-3.5 text-sm text-slate-500">{m.specialite}</td>
                  <td className="px-6 py-3.5 text-sm text-slate-600 text-center">{m.patients}</td>
                  <td className="px-6 py-3.5 text-sm text-slate-600 text-center">{m.rdv_mois}</td>
                  <td className="px-6 py-3.5 text-center">
                    <span className={`px-2.5 py-1 rounded-lg text-xs font-semibold ${
                      m.taux_presence >= 70 ? 'bg-primary-50 text-primary' :
                      m.taux_presence >= 40 ? 'bg-amber-50 text-amber-600' :
                      'bg-red-50 text-red-500'
                    }`}>
                      {m.taux_presence}%
                    </span>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

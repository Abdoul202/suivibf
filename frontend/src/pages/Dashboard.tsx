import { useEffect, useState } from 'react';
import {
  Users, CalendarDays, AlertTriangle, MessageSquare,
  ClipboardList, Star, TrendingUp, Activity,
} from 'lucide-react';
import StatCard from '../components/StatCard';
import api from '../lib/api';

interface Stats {
  patients_total: number;
  rdv_aujourd_hui: number;
  alertes_actives: number;
  alertes_critiques: number;
  questionnaires_en_attente: number;
  messages_non_lus: number;
  note_moyenne: number | null;
  taux_presence_semaine: number | null;
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    api.get('/stats/dashboard').then((r) => setStats(r.data)).catch(() => {});
  }, []);

  if (!stats) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="flex flex-col items-center gap-3">
          <div className="animate-spin h-10 w-10 border-4 border-primary border-t-transparent rounded-full" />
          <p className="text-sm text-slate-400">Chargement du tableau de bord...</p>
        </div>
      </div>
    );
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900">Tableau de bord</h1>
        <p className="text-sm text-slate-400 mt-1">Vue d'ensemble de votre activite</p>
      </div>

      {/* Top banner */}
      <div className="bg-gradient-to-r from-[#065F46] via-[#047857] to-[#0D9488] rounded-2xl p-6 mb-8 text-white relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-400/10 rounded-full -translate-y-1/2 translate-x-1/3 blur-2xl" />
        <div className="relative z-10 flex items-center justify-between">
          <div>
            <p className="text-emerald-200/70 text-sm mb-1">Bienvenue sur SuiviBF</p>
            <h2 className="text-xl font-bold">
              {stats.alertes_critiques > 0
                ? `${stats.alertes_critiques} alerte(s) critique(s) en attente`
                : `${stats.rdv_aujourd_hui} rendez-vous aujourd'hui`}
            </h2>
          </div>
          <Activity size={48} className="text-white/10" />
        </div>
      </div>

      {/* Main stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5 mb-8">
        <StatCard
          label="Patients suivis"
          value={stats.patients_total}
          icon={Users}
          color="text-primary"
          bgColor="bg-primary-50"
        />
        <StatCard
          label="RDV aujourd'hui"
          value={stats.rdv_aujourd_hui}
          icon={CalendarDays}
          color="text-blue-600"
          bgColor="bg-blue-50"
        />
        <StatCard
          label="Alertes actives"
          value={stats.alertes_actives}
          icon={AlertTriangle}
          color={stats.alertes_critiques > 0 ? 'text-red-500' : 'text-amber-500'}
          bgColor={stats.alertes_critiques > 0 ? 'bg-red-50' : 'bg-amber-50'}
        />
        <StatCard
          label="Messages non lus"
          value={stats.messages_non_lus}
          icon={MessageSquare}
          color="text-violet-500"
          bgColor="bg-violet-50"
        />
      </div>

      {/* Secondary stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <StatCard
          label="Questionnaires en attente"
          value={stats.questionnaires_en_attente}
          icon={ClipboardList}
          color="text-orange-500"
          bgColor="bg-orange-50"
        />
        <StatCard
          label="Note moyenne"
          value={stats.note_moyenne ? `${stats.note_moyenne}/5` : '-'}
          icon={Star}
          color="text-amber-500"
          bgColor="bg-amber-50"
        />
        <StatCard
          label="Taux presence (semaine)"
          value={stats.taux_presence_semaine ? `${stats.taux_presence_semaine}%` : '-'}
          icon={TrendingUp}
          color="text-primary"
          bgColor="bg-primary-50"
        />
      </div>
    </div>
  );
}

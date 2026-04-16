import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Users, CalendarDays, AlertTriangle,
  MessageSquare, Pill, ClipboardList, FolderOpen,
  Star, Megaphone, Building2, LogOut, Activity,
  ShieldCheck, BarChart3, QrCode, UserCog, AlertCircle,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const medecinLinks = [
  { to: '/', icon: LayoutDashboard, label: 'Tableau de bord' },
  { to: '/patients', icon: Users, label: 'Patients' },
  { to: '/patients-risque', icon: AlertCircle, label: 'Patients a risque' },
  { to: '/rendezvous', icon: CalendarDays, label: 'Rendez-vous' },
  { to: '/alertes', icon: AlertTriangle, label: 'Alertes' },
  { to: '/messages', icon: MessageSquare, label: 'Messages' },
  { to: '/rappels', icon: Pill, label: 'Rappels' },
  { to: '/questionnaires', icon: ClipboardList, label: 'Questionnaires' },
  { to: '/modeles', icon: FolderOpen, label: 'Modeles suivi' },
  { to: '/qrcode', icon: QrCode, label: 'QR Code liaison' },
  { to: '/statistiques', icon: BarChart3, label: 'Statistiques' },
  { to: '/notations', icon: Star, label: 'Notations' },
];

const adminLinks = [
  { to: '/admin/medecins', icon: UserCog, label: 'Gestion medecins' },
  { to: '/admin/stats', icon: ShieldCheck, label: 'Stats etablissement' },
  { to: '/campagnes', icon: Megaphone, label: 'Campagnes' },
  { to: '/etablissements', icon: Building2, label: 'Etablissements' },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const isAdmin = user?.role === 'admin';

  return (
    <aside className="w-[270px] bg-gradient-to-b from-[#065F46] via-[#047857] to-[#065F46] flex flex-col min-h-screen">
      {/* Logo */}
      <div className="px-6 py-7">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-white/15 backdrop-blur flex items-center justify-center">
            <Activity size={18} className="text-emerald-200" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white tracking-tight">SuiviBF</h1>
            <p className="text-[10px] text-emerald-300/60 uppercase tracking-widest">Post-consultation</p>
          </div>
        </div>
      </div>

      {/* User badge */}
      <div className="mx-4 mb-5 px-4 py-3 rounded-xl bg-white/8 border border-white/5">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-emerald-300/20 flex items-center justify-center text-xs font-bold text-emerald-200">
            {user?.prenom?.[0] || user?.email?.[0]?.toUpperCase() || 'M'}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-medium text-white truncate">
              {user?.prenom ? `Dr. ${user.prenom}` : user?.email}
            </p>
            <p className="text-[11px] text-emerald-300/50">{isAdmin ? 'Administrateur' : 'Medecin'}</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 space-y-0.5 overflow-auto">
        <p className="px-4 pt-1 pb-2 text-[10px] font-semibold text-emerald-300/40 uppercase tracking-wider">Suivi</p>
        {medecinLinks.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-2 rounded-xl text-[13px] font-medium transition-all duration-200 ${
                isActive
                  ? 'bg-white text-emerald-700 shadow-lg shadow-black/10'
                  : 'text-emerald-100/70 hover:bg-white/8 hover:text-white'
              }`
            }
          >
            <Icon size={16} />
            {label}
          </NavLink>
        ))}

        {isAdmin && (
          <>
            <p className="px-4 pt-4 pb-2 text-[10px] font-semibold text-emerald-300/40 uppercase tracking-wider">Administration</p>
            {adminLinks.map(({ to, icon: Icon, label }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-2 rounded-xl text-[13px] font-medium transition-all duration-200 ${
                    isActive
                      ? 'bg-white text-emerald-700 shadow-lg shadow-black/10'
                      : 'text-emerald-100/70 hover:bg-white/8 hover:text-white'
                  }`
                }
              >
                <Icon size={16} />
                {label}
              </NavLink>
            ))}
          </>
        )}
      </nav>

      {/* Logout */}
      <div className="p-3 mt-2">
        <button
          onClick={logout}
          className="flex items-center gap-3 px-4 py-2.5 rounded-xl text-[13px] font-medium text-emerald-200/50 hover:bg-red-500/15 hover:text-red-300 w-full transition-all duration-200"
        >
          <LogOut size={16} />
          Deconnexion
        </button>
      </div>
    </aside>
  );
}

import { useEffect, useState } from 'react';
import { Plus, UserCog, X, ToggleLeft, ToggleRight } from 'lucide-react';
import api from '../lib/api';

interface MedecinData {
  id: number;
  nom: string;
  prenom: string;
  specialite: string;
  service: string;
  email: string;
  telephone: string;
  actif: boolean;
  role: string;
  created_at: string;
}

export default function AdminMedecins() {
  const [medecins, setMedecins] = useState<MedecinData[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    nom: '', prenom: '', email: '', password: '', specialite: '', service: '', telephone: '',
  });

  const fetchM = () => { api.get('/medecins/').then((r) => setMedecins(r.data)).catch(() => {}); };
  useEffect(() => { fetchM(); }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/medecins/', form);
    setForm({ nom: '', prenom: '', email: '', password: '', specialite: '', service: '', telephone: '' });
    setShowForm(false);
    fetchM();
  };

  const toggleActive = async (id: number) => {
    await api.patch(`/medecins/${id}/toggle`);
    fetchM();
  };

  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Gestion medecins</h1>
          <p className="text-sm text-slate-400 mt-1">{medecins.length} compte(s) medecin</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Ajouter medecin'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-700 mb-4">Nouveau compte medecin</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <input placeholder="Nom" value={form.nom} onChange={(e) => setForm({ ...form, nom: e.target.value })} required className={inputClass} />
            <input placeholder="Prenom" value={form.prenom} onChange={(e) => setForm({ ...form, prenom: e.target.value })} required className={inputClass} />
            <input placeholder="Specialite" value={form.specialite} onChange={(e) => setForm({ ...form, specialite: e.target.value })} className={inputClass} />
            <input type="email" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required className={inputClass} />
            <input type="password" placeholder="Mot de passe" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required className={inputClass} />
            <input placeholder="Telephone" value={form.telephone} onChange={(e) => setForm({ ...form, telephone: e.target.value })} className={inputClass} />
          </div>
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Creer le compte
          </button>
        </form>
      )}

      <div className="bg-white rounded-2xl border border-slate-100 overflow-hidden shadow-sm">
        <table className="w-full">
          <thead className="bg-slate-50/80">
            <tr>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Medecin</th>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Specialite</th>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Email</th>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Statut</th>
              <th className="text-right px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-50">
            {medecins.map((m) => (
              <tr key={m.id} className="hover:bg-primary-50/20 transition-colors">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary-100 to-primary-200 flex items-center justify-center text-xs font-bold text-primary">
                      {m.prenom[0]}{m.nom[0]}
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-900">Dr. {m.prenom} {m.nom}</p>
                      <p className="text-xs text-slate-400">{m.role}</p>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 text-sm text-slate-600">{m.specialite}</td>
                <td className="px-6 py-4 text-sm text-slate-500">{m.email}</td>
                <td className="px-6 py-4">
                  <span className={`px-2.5 py-1 rounded-lg text-xs font-semibold ${m.actif ? 'bg-primary-50 text-primary' : 'bg-red-50 text-red-500'}`}>
                    {m.actif ? 'Actif' : 'Desactive'}
                  </span>
                </td>
                <td className="px-6 py-4 text-right">
                  <button onClick={() => toggleActive(m.id)}
                    className="p-2 rounded-xl hover:bg-slate-50 transition-colors" title={m.actif ? 'Desactiver' : 'Activer'}>
                    {m.actif
                      ? <ToggleRight size={20} className="text-primary" />
                      : <ToggleLeft size={20} className="text-slate-300" />}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

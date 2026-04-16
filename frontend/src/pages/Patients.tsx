import { useEffect, useState } from 'react';
import { Plus, Search, Phone, X } from 'lucide-react';
import api from '../lib/api';

interface Patient {
  id: number;
  nom: string;
  prenom: string;
  telephone: string;
  langue: string;
  actif: boolean;
  created_at: string;
}

export default function Patients() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [search, setSearch] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ nom: '', prenom: '', telephone: '', langue: 'fr' });
  const [loading, setLoading] = useState(true);

  const fetchPatients = () => {
    setLoading(true);
    api.get('/patients/', { params: { search } })
      .then((r) => setPatients(r.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => { fetchPatients(); }, [search]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/patients/', form);
    setForm({ nom: '', prenom: '', telephone: '', langue: 'fr' });
    setShowForm(false);
    fetchPatients();
  };

  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Patients</h1>
          <p className="text-sm text-slate-400 mt-1">{patients.length} patient(s) enregistre(s)</p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300"
        >
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Nouveau patient'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-700 mb-4">Ajouter un patient</h3>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <input placeholder="Nom" value={form.nom} onChange={(e) => setForm({ ...form, nom: e.target.value })} required className={inputClass} />
            <input placeholder="Prenom" value={form.prenom} onChange={(e) => setForm({ ...form, prenom: e.target.value })} required className={inputClass} />
            <input placeholder="+22670123456" value={form.telephone} onChange={(e) => setForm({ ...form, telephone: e.target.value })} required className={inputClass} />
            <select value={form.langue} onChange={(e) => setForm({ ...form, langue: e.target.value })} className={inputClass}>
              <option value="fr">Francais</option>
              <option value="moore">Moore</option>
            </select>
          </div>
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Enregistrer
          </button>
        </form>
      )}

      <div className="relative mb-5">
        <Search size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" />
        <input
          placeholder="Rechercher un patient..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full pl-11 pr-4 py-3 rounded-xl border border-slate-200 text-sm bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all shadow-sm"
        />
      </div>

      <div className="bg-white rounded-2xl border border-slate-100 overflow-hidden shadow-sm">
        <table className="w-full">
          <thead className="bg-slate-50/80">
            <tr>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Nom complet</th>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Telephone</th>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Langue</th>
              <th className="text-left px-6 py-4 text-[11px] font-semibold text-slate-400 uppercase tracking-wider">Inscrit le</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-50">
            {loading ? (
              <tr><td colSpan={4} className="text-center py-12 text-slate-300">
                <div className="animate-spin h-6 w-6 border-2 border-primary border-t-transparent rounded-full mx-auto" />
              </td></tr>
            ) : patients.length === 0 ? (
              <tr><td colSpan={4} className="text-center py-12 text-slate-300 text-sm">Aucun patient trouve</td></tr>
            ) : (
              patients.map((p) => (
                <tr key={p.id} className="hover:bg-primary-50/30 transition-colors duration-150">
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary-100 to-primary-200 flex items-center justify-center text-xs font-bold text-primary">
                        {p.prenom[0]}{p.nom[0]}
                      </div>
                      <span className="text-sm font-medium text-slate-900">{p.prenom} {p.nom}</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-slate-600">
                    <span className="flex items-center gap-2">
                      <Phone size={13} className="text-slate-300" />
                      {p.telephone}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span className="px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-100 text-slate-600">
                      {p.langue === 'fr' ? 'Francais' : 'Moore'}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-slate-400">
                    {new Date(p.created_at).toLocaleDateString('fr-FR')}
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

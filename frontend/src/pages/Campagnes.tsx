import { useEffect, useState } from 'react';
import { Plus, Megaphone, Trash2, X } from 'lucide-react';
import api from '../lib/api';

interface Campagne {
  id: number;
  titre: string;
  message: string;
  canal: string;
  statut: string;
  nb_envoyes: number;
  date_envoi: string | null;
  created_at: string;
}

const statutColors: Record<string, string> = {
  brouillon: 'bg-slate-50 text-slate-500 border border-slate-200',
  planifie: 'bg-blue-50 text-blue-600 border border-blue-200',
  envoye: 'bg-primary-50 text-primary border border-primary-200',
};

export default function Campagnes() {
  const [campagnes, setCampagnes] = useState<Campagne[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ titre: '', message: '', canal: 'push_sms' });

  const fetchC = () => { api.get('/campagnes/').then((r) => setCampagnes(r.data)).catch(() => {}); };
  useEffect(() => { fetchC(); }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/campagnes/', form);
    setForm({ titre: '', message: '', canal: 'push_sms' });
    setShowForm(false);
    fetchC();
  };

  const handleDelete = async (id: number) => { await api.delete(`/campagnes/${id}`); fetchC(); };
  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Campagnes</h1>
          <p className="text-sm text-slate-400 mt-1">Envois groupes de rappels</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Nouvelle campagne'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <input placeholder="Titre" value={form.titre} onChange={(e) => setForm({ ...form, titre: e.target.value })} required className={inputClass} />
            <select value={form.canal} onChange={(e) => setForm({ ...form, canal: e.target.value })} className={inputClass}>
              <option value="push">Push</option><option value="sms">SMS</option><option value="push_sms">Push + SMS</option>
            </select>
          </div>
          <textarea placeholder="Message" value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} required rows={3} className={inputClass} />
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Creer
          </button>
        </form>
      )}

      <div className="space-y-3">
        {campagnes.length === 0 ? (
          <div className="text-center py-16 text-slate-300">
            <Megaphone size={40} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">Aucune campagne</p>
          </div>
        ) : (
          campagnes.map((c) => (
            <div key={c.id} className="bg-white rounded-2xl border border-slate-100 p-5 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow duration-300">
              <div className="flex items-center gap-4">
                <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-orange-50 to-orange-100 flex items-center justify-center">
                  <Megaphone size={18} className="text-orange-600" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-900">{c.titre}</p>
                  <p className="text-xs text-slate-400 line-clamp-1 mt-0.5">{c.message}</p>
                  <p className="text-xs text-slate-300 mt-0.5">Canal: {c.canal} — {c.nb_envoyes} envoyes</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span className={`px-3 py-1.5 rounded-xl text-xs font-semibold ${statutColors[c.statut]}`}>
                  {c.statut}
                </span>
                <button onClick={() => handleDelete(c.id)} className="p-2.5 rounded-xl hover:bg-red-50 text-slate-300 hover:text-red-500 transition-all">
                  <Trash2 size={15} />
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

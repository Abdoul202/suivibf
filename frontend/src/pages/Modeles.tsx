import { useEffect, useState } from 'react';
import { Plus, FolderOpen, Trash2, X } from 'lucide-react';
import api from '../lib/api';

interface Modele {
  id: number;
  medecin_id: number | null;
  nom: string;
  description: string;
  rdv_planning: any[];
  questionnaires: any[];
  rappels_medicaments: any[];
}

export default function Modeles() {
  const [modeles, setModeles] = useState<Modele[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ nom: '', description: '' });

  const fetchModeles = () => { api.get('/modeles/').then((r) => setModeles(r.data)); };
  useEffect(() => { fetchModeles(); }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/modeles/', form);
    setForm({ nom: '', description: '' });
    setShowForm(false);
    fetchModeles();
  };

  const handleDelete = async (id: number) => { await api.delete(`/modeles/${id}`); fetchModeles(); };
  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Modeles de suivi</h1>
          <p className="text-sm text-slate-400 mt-1">Templates reutilisables</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Nouveau modele'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input placeholder="Nom du modele" value={form.nom} onChange={(e) => setForm({ ...form, nom: e.target.value })} required className={inputClass} />
            <input placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className={inputClass} />
          </div>
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Creer
          </button>
        </form>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {modeles.length === 0 ? (
          <div className="col-span-full text-center py-16 text-slate-300">
            <FolderOpen size={40} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">Aucun modele</p>
          </div>
        ) : (
          modeles.map((m) => (
            <div key={m.id} className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm hover:shadow-md transition-shadow duration-300">
              <div className="flex items-start justify-between mb-4">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-50 to-indigo-100 flex items-center justify-center">
                  <FolderOpen size={18} className="text-indigo-600" />
                </div>
                {m.medecin_id && (
                  <button onClick={() => handleDelete(m.id)} className="p-2 rounded-xl hover:bg-red-50 text-slate-300 hover:text-red-500 transition-all">
                    <Trash2 size={14} />
                  </button>
                )}
              </div>
              <h3 className="text-sm font-bold text-slate-900 mb-1">{m.nom}</h3>
              <p className="text-xs text-slate-400 mb-4 leading-relaxed">{m.description || 'Pas de description'}</p>
              <div className="flex gap-2 flex-wrap">
                <span className="px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-blue-50 text-blue-600">{m.rdv_planning.length} RDV</span>
                <span className="px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-violet-50 text-violet-600">{m.questionnaires.length} quest.</span>
                <span className="px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-primary-50 text-primary">{m.rappels_medicaments.length} rappels</span>
              </div>
              {!m.medecin_id && (
                <span className="mt-3 inline-block px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-slate-50 text-slate-400 border border-slate-200">
                  Systeme
                </span>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

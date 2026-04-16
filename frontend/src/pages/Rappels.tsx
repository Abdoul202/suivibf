import { useEffect, useState } from 'react';
import { Plus, Pill, Trash2, X } from 'lucide-react';
import api from '../lib/api';

interface Rappel {
  id: number;
  patient_id: number;
  nom_medicament: string;
  frequence: string;
  heures: string[];
  date_debut: string;
  date_fin: string;
  actif: boolean;
}

export default function Rappels() {
  const [rappels, setRappels] = useState<Rappel[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    patient_id: '', nom_medicament: '', frequence: '2x/j',
    heures: '08:00,20:00', date_debut: '', date_fin: '',
  });

  const fetchRappels = () => { api.get('/rappels/').then((r) => setRappels(r.data)); };
  useEffect(() => { fetchRappels(); }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/rappels/', {
      patient_id: parseInt(form.patient_id), nom_medicament: form.nom_medicament,
      frequence: form.frequence, heures: form.heures.split(',').map((h) => h.trim()),
      date_debut: form.date_debut, date_fin: form.date_fin,
    });
    setShowForm(false);
    fetchRappels();
  };

  const handleDelete = async (id: number) => { await api.delete(`/rappels/${id}`); fetchRappels(); };
  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Rappels medicaments</h1>
          <p className="text-sm text-slate-400 mt-1">Gestion des traitements patients</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Nouveau rappel'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-700 mb-4">Ajouter un rappel</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <input type="number" placeholder="ID Patient" value={form.patient_id}
              onChange={(e) => setForm({ ...form, patient_id: e.target.value })} required className={inputClass} />
            <input placeholder="Nom medicament" value={form.nom_medicament}
              onChange={(e) => setForm({ ...form, nom_medicament: e.target.value })} required className={inputClass} />
            <select value={form.frequence} onChange={(e) => setForm({ ...form, frequence: e.target.value })} className={inputClass}>
              <option value="1x/j">1x/jour</option><option value="2x/j">2x/jour</option><option value="3x/j">3x/jour</option>
            </select>
            <input placeholder="Heures (08:00,14:00,20:00)" value={form.heures}
              onChange={(e) => setForm({ ...form, heures: e.target.value })} className={inputClass} />
            <input type="date" value={form.date_debut} onChange={(e) => setForm({ ...form, date_debut: e.target.value })} required className={inputClass} />
            <input type="date" value={form.date_fin} onChange={(e) => setForm({ ...form, date_fin: e.target.value })} required className={inputClass} />
          </div>
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Creer
          </button>
        </form>
      )}

      <div className="space-y-3">
        {rappels.length === 0 ? (
          <div className="text-center py-16 text-slate-300">
            <Pill size={40} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">Aucun rappel</p>
          </div>
        ) : (
          rappels.map((r) => (
            <div key={r.id} className="bg-white rounded-2xl border border-slate-100 p-5 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow duration-300">
              <div className="flex items-center gap-4">
                <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center">
                  <Pill size={18} className="text-primary" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-900">{r.nom_medicament}</p>
                  <p className="text-xs text-slate-400 mt-0.5">Patient #{r.patient_id} — {r.frequence} — {r.heures.join(', ')}</p>
                  <p className="text-xs text-slate-300 mt-0.5">Du {r.date_debut} au {r.date_fin}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span className={`px-3 py-1.5 rounded-xl text-xs font-semibold ${r.actif ? 'bg-primary-50 text-primary border border-primary-200' : 'bg-slate-50 text-slate-400 border border-slate-200'}`}>
                  {r.actif ? 'Actif' : 'Termine'}
                </span>
                <button onClick={() => handleDelete(r.id)} className="p-2.5 rounded-xl hover:bg-red-50 text-slate-300 hover:text-red-500 transition-all">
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

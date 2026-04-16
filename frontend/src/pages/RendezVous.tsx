import { useEffect, useState } from 'react';
import { Plus, Calendar, X } from 'lucide-react';
import api from '../lib/api';

interface RDV {
  id: number;
  patient_id: number;
  date_heure: string;
  motif: string;
  statut: string;
}

const statutColors: Record<string, string> = {
  a_venir: 'bg-blue-50 text-blue-700 border border-blue-200',
  confirme: 'bg-emerald-50 text-emerald-700 border border-emerald-200',
  effectue: 'bg-slate-50 text-slate-500 border border-slate-200',
  rate: 'bg-red-50 text-red-600 border border-red-200',
  annule: 'bg-slate-50 text-slate-400 border border-slate-200',
  reporte: 'bg-amber-50 text-amber-700 border border-amber-200',
};

const statutLabels: Record<string, string> = {
  a_venir: 'A venir', confirme: 'Confirme', effectue: 'Effectue',
  rate: 'Rate', annule: 'Annule', reporte: 'Reporte',
};

export default function RendezVous() {
  const [rdvs, setRdvs] = useState<RDV[]>([]);
  const [filter, setFilter] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ patient_id: '', date_heure: '', motif: '' });

  const fetchRdvs = () => {
    api.get('/rendezvous/', { params: filter ? { statut: filter } : {} })
      .then((r) => setRdvs(r.data));
  };

  useEffect(() => { fetchRdvs(); }, [filter]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/rendezvous/', {
      patient_id: parseInt(form.patient_id), date_heure: form.date_heure, motif: form.motif,
    });
    setForm({ patient_id: '', date_heure: '', motif: '' });
    setShowForm(false);
    fetchRdvs();
  };

  const updateStatut = async (id: number, statut: string) => {
    await api.patch(`/rendezvous/${id}`, { statut });
    fetchRdvs();
  };

  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Rendez-vous</h1>
          <p className="text-sm text-slate-400 mt-1">Gestion des consultations</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Nouveau RDV'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <input type="number" placeholder="ID Patient" value={form.patient_id}
              onChange={(e) => setForm({ ...form, patient_id: e.target.value })} required className={inputClass} />
            <input type="datetime-local" value={form.date_heure}
              onChange={(e) => setForm({ ...form, date_heure: e.target.value })} required className={inputClass} />
            <input placeholder="Motif" value={form.motif}
              onChange={(e) => setForm({ ...form, motif: e.target.value })} className={inputClass} />
          </div>
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Creer
          </button>
        </form>
      )}

      <div className="flex gap-2 mb-5 flex-wrap">
        {['', 'a_venir', 'confirme', 'effectue', 'rate', 'annule'].map((s) => (
          <button key={s} onClick={() => setFilter(s)}
            className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all duration-200 ${
              filter === s
                ? 'bg-primary text-white shadow-md shadow-primary/20'
                : 'bg-white border border-slate-200 text-slate-500 hover:border-primary/30 hover:text-primary'
            }`}>
            {s ? statutLabels[s] : 'Tous'}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {rdvs.length === 0 ? (
          <div className="text-center py-16 text-slate-300">
            <Calendar size={40} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">Aucun rendez-vous</p>
          </div>
        ) : (
          rdvs.map((rdv) => (
            <div key={rdv.id} className="bg-white rounded-2xl border border-slate-100 p-5 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow duration-300">
              <div className="flex items-center gap-4">
                <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-blue-50 to-blue-100 flex items-center justify-center">
                  <Calendar size={18} className="text-blue-600" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-900">
                    {new Date(rdv.date_heure).toLocaleString('fr-FR')}
                  </p>
                  <p className="text-xs text-slate-400 mt-0.5">Patient #{rdv.patient_id} — {rdv.motif || 'Pas de motif'}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span className={`px-3 py-1.5 rounded-xl text-xs font-semibold ${statutColors[rdv.statut]}`}>
                  {statutLabels[rdv.statut]}
                </span>
                {(rdv.statut === 'a_venir' || rdv.statut === 'confirme') && (
                  <select
                    onChange={(e) => e.target.value && updateStatut(rdv.id, e.target.value)}
                    defaultValue=""
                    className="text-xs border border-slate-200 rounded-xl px-3 py-2 outline-none bg-slate-50 focus:border-primary transition-colors">
                    <option value="" disabled>Action</option>
                    {rdv.statut === 'a_venir' && <option value="confirme">Confirmer</option>}
                    {rdv.statut === 'confirme' && <option value="effectue">Effectue</option>}
                    {rdv.statut === 'confirme' && <option value="rate">Rate</option>}
                    <option value="annule">Annuler</option>
                    <option value="reporte">Reporter</option>
                  </select>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

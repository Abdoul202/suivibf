import { useEffect, useState } from 'react';
import { Plus, Building2, MapPin, X } from 'lucide-react';
import api from '../lib/api';

interface Etablissement {
  id: number;
  nom: string;
  type: string;
  adresse: string;
  telephone: string;
}

const typeConfig: Record<string, { color: string; bg: string }> = {
  hopital: { color: 'text-blue-600', bg: 'bg-blue-50 border border-blue-200' },
  clinique: { color: 'text-violet-600', bg: 'bg-violet-50 border border-violet-200' },
  csps: { color: 'text-primary', bg: 'bg-primary-50 border border-primary-200' },
};

export default function Etablissements() {
  const [etabs, setEtabs] = useState<Etablissement[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ nom: '', type: 'hopital', adresse: '', telephone: '' });

  const fetchE = () => { api.get('/etablissements/').then((r) => setEtabs(r.data)); };
  useEffect(() => { fetchE(); }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/etablissements/', form);
    setForm({ nom: '', type: 'hopital', adresse: '', telephone: '' });
    setShowForm(false);
    fetchE();
  };

  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Etablissements</h1>
          <p className="text-sm text-slate-400 mt-1">Hopitaux, cliniques et CSPS</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Ajouter'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <input placeholder="Nom" value={form.nom} onChange={(e) => setForm({ ...form, nom: e.target.value })} required className={inputClass} />
            <select value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })} className={inputClass}>
              <option value="hopital">Hopital</option><option value="clinique">Clinique</option><option value="csps">CSPS</option>
            </select>
            <input placeholder="Adresse" value={form.adresse} onChange={(e) => setForm({ ...form, adresse: e.target.value })} className={inputClass} />
            <input placeholder="Telephone" value={form.telephone} onChange={(e) => setForm({ ...form, telephone: e.target.value })} className={inputClass} />
          </div>
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Enregistrer
          </button>
        </form>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {etabs.length === 0 ? (
          <div className="col-span-full text-center py-16 text-slate-300">
            <Building2 size={40} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">Aucun etablissement</p>
          </div>
        ) : (
          etabs.map((e) => {
            const cfg = typeConfig[e.type] || typeConfig.hopital;
            return (
              <div key={e.id} className="bg-white rounded-2xl border border-slate-100 p-6 shadow-sm hover:shadow-md transition-shadow duration-300">
                <div className="flex items-start gap-3 mb-4">
                  <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center">
                    <Building2 size={18} className="text-primary" />
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">{e.nom}</h3>
                    <span className={`inline-block mt-1.5 px-2.5 py-1 rounded-lg text-[11px] font-semibold ${cfg.bg} ${cfg.color}`}>
                      {e.type.toUpperCase()}
                    </span>
                  </div>
                </div>
                {e.adresse && (
                  <p className="text-xs text-slate-400 flex items-center gap-1.5 mb-1">
                    <MapPin size={12} className="text-slate-300" /> {e.adresse}
                  </p>
                )}
                {e.telephone && (
                  <p className="text-xs text-slate-400">{e.telephone}</p>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

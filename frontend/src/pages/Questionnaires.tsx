import { useEffect, useState } from 'react';
import { Plus, ClipboardList, ChevronDown, ChevronUp, X } from 'lucide-react';
import api from '../lib/api';

interface Questionnaire {
  id: number;
  patient_id: number;
  titre: string;
  questions: { id: number; texte: string; type: string }[];
  reponses: Record<string, any> | null;
  statut: string;
  date_envoi: string;
  date_reponse: string | null;
}

export default function Questionnaires() {
  const [questionnaires, setQuestionnaires] = useState<Questionnaire[]>([]);
  const [expanded, setExpanded] = useState<number | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ patient_id: '', titre: '', questions: '' });

  const fetchQ = () => { api.get('/questionnaires/').then((r) => setQuestionnaires(r.data)); };
  useEffect(() => { fetchQ(); }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    const questions = form.questions.split('\n').filter(Boolean).map((q, i) => ({
      id: i + 1, texte: q.trim(), type: 'texte',
    }));
    await api.post('/questionnaires/', { patient_id: parseInt(form.patient_id), titre: form.titre, questions });
    setShowForm(false);
    fetchQ();
  };

  const inputClass = "w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Questionnaires</h1>
          <p className="text-sm text-slate-400 mt-1">Suivi de l'etat des patients</p>
        </div>
        <button onClick={() => setShowForm(!showForm)}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
          {showForm ? <X size={16} /> : <Plus size={16} />}
          {showForm ? 'Fermer' : 'Nouveau'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="bg-white rounded-2xl border border-slate-100 p-6 mb-6 shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <input type="number" placeholder="ID Patient" value={form.patient_id}
              onChange={(e) => setForm({ ...form, patient_id: e.target.value })} required className={inputClass} />
            <input placeholder="Titre" value={form.titre}
              onChange={(e) => setForm({ ...form, titre: e.target.value })} required className={inputClass} />
          </div>
          <textarea placeholder="Questions (une par ligne)" value={form.questions}
            onChange={(e) => setForm({ ...form, questions: e.target.value })} rows={4}
            className={inputClass} />
          <button type="submit" className="mt-4 px-6 py-2.5 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
            Envoyer
          </button>
        </form>
      )}

      <div className="space-y-3">
        {questionnaires.length === 0 ? (
          <div className="text-center py-16 text-slate-300">
            <ClipboardList size={40} className="mx-auto mb-3 opacity-50" />
            <p className="text-sm">Aucun questionnaire</p>
          </div>
        ) : (
          questionnaires.map((q) => (
            <div key={q.id} className="bg-white rounded-2xl border border-slate-100 shadow-sm overflow-hidden">
              <button onClick={() => setExpanded(expanded === q.id ? null : q.id)}
                className="w-full p-5 flex items-center justify-between text-left hover:bg-slate-50/50 transition-colors">
                <div className="flex items-center gap-4">
                  <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-violet-50 to-violet-100 flex items-center justify-center">
                    <ClipboardList size={18} className="text-violet-600" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-slate-900">{q.titre}</p>
                    <p className="text-xs text-slate-400 mt-0.5">Patient #{q.patient_id} — {q.questions.length} questions — {new Date(q.date_envoi).toLocaleDateString('fr-FR')}</p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <span className={`px-3 py-1.5 rounded-xl text-xs font-semibold ${
                    q.statut === 'rempli'
                      ? 'bg-primary-50 text-primary border border-primary-200'
                      : 'bg-amber-50 text-amber-600 border border-amber-200'
                  }`}>
                    {q.statut === 'rempli' ? 'Rempli' : 'En attente'}
                  </span>
                  {expanded === q.id ? <ChevronUp size={16} className="text-slate-400" /> : <ChevronDown size={16} className="text-slate-400" />}
                </div>
              </button>
              {expanded === q.id && (
                <div className="px-5 pb-5 border-t border-slate-50 pt-4 ml-15">
                  {q.questions.map((question) => (
                    <div key={question.id} className="mb-3 pl-4 border-l-2 border-slate-100">
                      <p className="text-sm text-slate-700">{question.id}. {question.texte}</p>
                      {q.reponses && (
                        <p className="text-sm text-primary font-medium mt-1">
                          {String(q.reponses[String(question.id)] ?? '-')}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

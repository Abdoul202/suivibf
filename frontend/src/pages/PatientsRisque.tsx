import { useEffect, useState } from 'react';
import { AlertCircle, Phone } from 'lucide-react';
import api from '../lib/api';

interface Risk {
  type: string;
  label: string;
  severity: string;
}

interface PatientRisk {
  patient_id: number;
  nom: string;
  prenom: string;
  telephone: string;
  risks: Risk[];
  max_severity: string;
}

const severityConfig: Record<string, { bg: string; badge: string }> = {
  critical: { bg: 'border-red-200 bg-red-50/50', badge: 'bg-red-100 text-red-700' },
  high: { bg: 'border-amber-200 bg-amber-50/50', badge: 'bg-amber-100 text-amber-700' },
  medium: { bg: 'border-blue-200 bg-blue-50/50', badge: 'bg-blue-100 text-blue-700' },
};

export default function PatientsRisque() {
  const [patients, setPatients] = useState<PatientRisk[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/patients-risque/').then((r) => setPatients(r.data)).finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900">Patients a risque</h1>
        <p className="text-sm text-slate-400 mt-1">Patients necessitant une attention particuliere</p>
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="animate-spin h-8 w-8 border-3 border-primary border-t-transparent rounded-full" />
        </div>
      ) : patients.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-2xl border border-slate-100 shadow-sm">
          <div className="w-16 h-16 rounded-2xl bg-primary-50 flex items-center justify-center mx-auto mb-4">
            <AlertCircle size={28} className="text-primary" />
          </div>
          <p className="text-slate-500">Aucun patient a risque identifie</p>
          <p className="text-xs text-slate-300 mt-1">Tous vos patients sont bien suivis</p>
        </div>
      ) : (
        <div className="space-y-3">
          {patients.map((p) => {
            const cfg = severityConfig[p.max_severity] || severityConfig.medium;
            return (
              <div key={p.patient_id} className={`rounded-2xl border p-5 shadow-sm ${cfg.bg}`}>
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-4">
                    <div className="w-11 h-11 rounded-full bg-white/80 flex items-center justify-center text-sm font-bold text-slate-700 border border-slate-200">
                      {p.prenom[0]}{p.nom[0]}
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-slate-900">{p.prenom} {p.nom}</p>
                      <p className="text-xs text-slate-400 flex items-center gap-1 mt-0.5">
                        <Phone size={11} /> {p.telephone}
                      </p>
                      <div className="flex flex-wrap gap-2 mt-3">
                        {p.risks.map((r, i) => (
                          <span key={i} className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold ${severityConfig[r.severity]?.badge || 'bg-slate-100 text-slate-600'}`}>
                            {r.label}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

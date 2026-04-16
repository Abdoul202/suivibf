import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Activity, ArrowRight } from 'lucide-react';

export default function Login() {
  const [isRegister, setIsRegister] = useState(false);
  const [form, setForm] = useState({ email: '', password: '', nom: '', prenom: '', specialite: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, register } = useAuth();
  const nav = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (isRegister) {
        await register(form);
      } else {
        await login(form.email, form.password);
      }
      nav('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Erreur de connexion');
    } finally {
      setLoading(false);
    }
  };

  const set = (key: string) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm({ ...form, [key]: e.target.value });

  return (
    <div className="min-h-screen flex">
      {/* Left panel - branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-[#065F46] via-[#047857] to-[#0D9488] relative overflow-hidden">
        <div className="absolute inset-0">
          <div className="absolute top-20 -left-20 w-72 h-72 bg-emerald-400/10 rounded-full blur-3xl" />
          <div className="absolute bottom-20 right-10 w-96 h-96 bg-emerald-300/10 rounded-full blur-3xl" />
        </div>
        <div className="relative z-10 flex flex-col justify-center px-16">
          <div className="flex items-center gap-3 mb-8">
            <div className="w-12 h-12 rounded-2xl bg-white/15 backdrop-blur flex items-center justify-center">
              <Activity size={24} className="text-white" />
            </div>
            <span className="text-2xl font-bold text-white">SuiviBF</span>
          </div>
          <h2 className="text-4xl font-extrabold text-white leading-tight mb-4">
            Suivi post-consultation<br />
            <span className="text-emerald-300">intelligent</span>
          </h2>
          <p className="text-emerald-100/70 text-lg leading-relaxed max-w-md">
            Restez connecte avec vos patients apres la consultation.
            Rappels, alertes, questionnaires — tout en un.
          </p>
          <div className="mt-12 flex gap-6">
            {[
              { n: '25+', l: 'Fonctionnalites' },
              { n: 'SMS', l: 'et Push' },
              { n: '100%', l: 'Securise' },
            ].map((s) => (
              <div key={s.l} className="text-center">
                <p className="text-2xl font-bold text-white">{s.n}</p>
                <p className="text-xs text-emerald-300/60 mt-1">{s.l}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right panel - form */}
      <div className="flex-1 flex items-center justify-center p-6 bg-slate-50">
        <div className="w-full max-w-md">
          <div className="lg:hidden text-center mb-8">
            <div className="flex items-center justify-center gap-2 mb-2">
              <Activity size={24} className="text-primary" />
              <span className="text-2xl font-bold text-primary">SuiviBF</span>
            </div>
            <p className="text-slate-400 text-sm">Suivi post-consultation medical</p>
          </div>

          <div className="bg-white rounded-2xl p-8 shadow-sm border border-slate-100">
            <h2 className="text-2xl font-bold text-slate-900 mb-1">
              {isRegister ? 'Creer un compte' : 'Bon retour'}
            </h2>
            <p className="text-sm text-slate-400 mb-8">
              {isRegister ? 'Remplissez vos informations' : 'Connectez-vous a votre espace'}
            </p>

            {error && (
              <div className="mb-5 p-3.5 rounded-xl bg-red-50 border border-red-100 text-red-600 text-sm">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {isRegister && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <input
                      placeholder="Nom"
                      value={form.nom}
                      onChange={set('nom')}
                      required
                      className="w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all"
                    />
                    <input
                      placeholder="Prenom"
                      value={form.prenom}
                      onChange={set('prenom')}
                      required
                      className="w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all"
                    />
                  </div>
                  <input
                    placeholder="Specialite"
                    value={form.specialite}
                    onChange={set('specialite')}
                    className="w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all"
                  />
                </>
              )}

              <input
                type="email"
                placeholder="Adresse email"
                value={form.email}
                onChange={set('email')}
                required
                className="w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all"
              />
              <input
                type="password"
                placeholder="Mot de passe"
                value={form.password}
                onChange={set('password')}
                required
                className="w-full px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all"
              />

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300 disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {loading ? (
                  <div className="animate-spin h-4 w-4 border-2 border-white border-t-transparent rounded-full" />
                ) : (
                  <>
                    {isRegister ? "S'inscrire" : 'Se connecter'}
                    <ArrowRight size={16} />
                  </>
                )}
              </button>
            </form>

            <p className="text-center text-sm text-slate-400 mt-6">
              {isRegister ? 'Deja un compte ?' : 'Pas encore de compte ?'}{' '}
              <button
                onClick={() => { setIsRegister(!isRegister); setError(''); }}
                className="text-primary font-semibold hover:underline"
              >
                {isRegister ? 'Se connecter' : "S'inscrire"}
              </button>
            </p>
          </div>

          {/* Demo accounts */}
          {!isRegister && (
            <div className="mt-5 bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">Comptes de demonstration</p>
              <div className="space-y-2">
                {[
                  { label: 'Admin', email: 'admin@suivibf.bf', password: 'admin123' },
                  { label: 'Medecin', email: 'kone@suivibf.bf', password: 'medecin123' },
                ].map((account) => (
                  <button
                    key={account.email}
                    onClick={() => {
                      setForm({ ...form, email: account.email, password: account.password });
                      setError('');
                    }}
                    className="w-full flex items-center justify-between px-4 py-2.5 rounded-xl border border-slate-100 hover:border-primary/30 hover:bg-primary-50/30 transition-all text-left"
                  >
                    <div>
                      <span className="text-xs font-semibold text-slate-700">{account.label}</span>
                      <span className="text-xs text-slate-400 ml-2">{account.email}</span>
                    </div>
                    <span className="text-[11px] text-primary font-medium">Remplir</span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

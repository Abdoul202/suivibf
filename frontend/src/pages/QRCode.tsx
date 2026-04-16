import { useState } from 'react';
import { QrCode, Copy, Check, RefreshCw } from 'lucide-react';
import api from '../lib/api';

interface QRData {
  token: string;
  medecin_nom: string;
  expires_at: string;
  qr_data: string;
}

export default function QRCodePage() {
  const [qr, setQr] = useState<QRData | null>(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  const generate = async () => {
    setLoading(true);
    try {
      const { data } = await api.post('/qrcode/generate');
      setQr(data);
    } finally {
      setLoading(false);
    }
  };

  const copyToken = () => {
    if (qr) {
      navigator.clipboard.writeText(qr.qr_data);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900">QR Code liaison</h1>
        <p className="text-sm text-slate-400 mt-1">Generez un QR code pour lier un nouveau patient</p>
      </div>

      <div className="max-w-lg mx-auto">
        <div className="bg-white rounded-2xl border border-slate-100 p-8 shadow-sm text-center">
          {!qr ? (
            <>
              <div className="w-20 h-20 rounded-2xl bg-primary-50 flex items-center justify-center mx-auto mb-6">
                <QrCode size={36} className="text-primary" />
              </div>
              <h3 className="text-lg font-bold text-slate-900 mb-2">Lier un patient</h3>
              <p className="text-sm text-slate-400 mb-6 leading-relaxed">
                Le patient scanne ce QR code avec l'application mobile SuiviBF
                pour se lier automatiquement a votre compte.
              </p>
              <button
                onClick={generate}
                disabled={loading}
                className="px-6 py-3 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/25 transition-all duration-300 disabled:opacity-50"
              >
                {loading ? 'Generation...' : 'Generer un QR Code'}
              </button>
            </>
          ) : (
            <>
              {/* QR Code visual representation */}
              <div className="w-52 h-52 mx-auto mb-6 bg-white border-2 border-slate-200 rounded-2xl flex items-center justify-center relative">
                <div className="grid grid-cols-8 gap-0.5 p-4">
                  {Array.from({ length: 64 }, (_, i) => (
                    <div
                      key={i}
                      className={`w-4 h-4 rounded-sm ${
                        // Pseudo-random pattern from token
                        qr.token.charCodeAt(i % qr.token.length) % 3 !== 0
                          ? 'bg-slate-900'
                          : 'bg-white'
                      }`}
                    />
                  ))}
                </div>
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="w-12 h-12 rounded-xl bg-white shadow-md flex items-center justify-center">
                    <QrCode size={20} className="text-primary" />
                  </div>
                </div>
              </div>

              <p className="text-sm font-semibold text-slate-900 mb-1">{qr.medecin_nom}</p>
              <p className="text-xs text-slate-400 mb-4">
                Expire le {new Date(qr.expires_at).toLocaleString('fr-FR')}
              </p>

              <div className="bg-slate-50 rounded-xl p-3 mb-4 flex items-center justify-between">
                <code className="text-xs text-slate-600 truncate flex-1 text-left">{qr.qr_data}</code>
                <button onClick={copyToken} className="ml-2 p-2 rounded-lg hover:bg-slate-200 transition-colors">
                  {copied ? <Check size={14} className="text-primary" /> : <Copy size={14} className="text-slate-400" />}
                </button>
              </div>

              <button
                onClick={generate}
                className="flex items-center gap-2 mx-auto px-4 py-2.5 text-sm font-medium text-slate-600 hover:text-primary transition-colors"
              >
                <RefreshCw size={14} />
                Regenerer
              </button>
            </>
          )}
        </div>

        <div className="mt-6 bg-gradient-to-r from-primary-50 to-emerald-50 rounded-2xl border border-primary-100 p-5">
          <h4 className="text-sm font-semibold text-emerald-800 mb-2">Comment ca marche ?</h4>
          <ol className="text-xs text-emerald-700 space-y-1.5 list-decimal list-inside leading-relaxed">
            <li>Generez un QR Code (valide 15 minutes, usage unique)</li>
            <li>Le patient ouvre l'app SuiviBF et scanne le code</li>
            <li>Le lien medecin-patient est cree automatiquement</li>
            <li>Vous pouvez commencer le suivi immediatement</li>
          </ol>
        </div>
      </div>
    </div>
  );
}

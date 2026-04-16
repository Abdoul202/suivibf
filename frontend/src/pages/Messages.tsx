import { useEffect, useState } from 'react';
import { Send, MessageSquare } from 'lucide-react';
import api from '../lib/api';

interface Message {
  id: number;
  liaison_id: number;
  auteur_type: string;
  contenu: string;
  lu: boolean;
  created_at: string;
}

export default function Messages() {
  const [selected, setSelected] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [text, setText] = useState('');
  const [liaisonInput, setLiaisonInput] = useState('');

  const loadMessages = async (liaisonId: number) => {
    setSelected(liaisonId);
    const { data } = await api.get(`/messages/liaison/${liaisonId}`);
    setMessages(data.reverse());
  };

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected || !text.trim()) return;
    await api.post('/messages/', { liaison_id: selected, contenu: text });
    setText('');
    loadMessages(selected);
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-extrabold text-slate-900">Messages</h1>
        <p className="text-sm text-slate-400 mt-1">Communication securisee medecin-patient</p>
      </div>

      <div className="bg-white rounded-2xl border border-slate-100 overflow-hidden shadow-sm" style={{ height: '70vh' }}>
        <div className="flex h-full">
          {/* Left panel */}
          <div className="w-80 border-r border-slate-100 flex flex-col">
            <div className="p-5 border-b border-slate-50">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Conversations</p>
            </div>
            <div className="flex-1 p-5 flex flex-col items-center justify-center">
              <div className="w-16 h-16 rounded-2xl bg-slate-50 flex items-center justify-center mb-4">
                <MessageSquare size={28} className="text-slate-200" />
              </div>
              <p className="text-sm text-slate-400 text-center mb-1">Entrez l'ID liaison</p>
              <p className="text-xs text-slate-300 text-center mb-4">pour charger une conversation</p>
              <div className="flex gap-2 w-full max-w-[200px]">
                <input
                  type="number"
                  placeholder="ID"
                  value={liaisonInput}
                  onChange={(e) => setLiaisonInput(e.target.value)}
                  className="flex-1 px-3 py-2.5 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary outline-none transition-all"
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && liaisonInput) loadMessages(parseInt(liaisonInput));
                  }}
                />
                <button
                  onClick={() => liaisonInput && loadMessages(parseInt(liaisonInput))}
                  className="px-3 py-2.5 bg-primary text-white rounded-xl text-sm hover:bg-primary-dark transition-colors"
                >
                  OK
                </button>
              </div>
            </div>
          </div>

          {/* Chat area */}
          <div className="flex-1 flex flex-col bg-slate-50/50">
            {selected ? (
              <>
                <div className="px-6 py-4 border-b border-slate-100 bg-white">
                  <p className="text-sm font-semibold text-slate-800">Liaison #{selected}</p>
                  <p className="text-xs text-slate-400">{messages.length} message(s)</p>
                </div>
                <div className="flex-1 overflow-auto p-5 space-y-3">
                  {messages.map((m) => (
                    <div key={m.id} className={`flex ${m.auteur_type === 'medecin' ? 'justify-end' : 'justify-start'}`}>
                      <div className={`max-w-[70%] px-4 py-3 text-sm leading-relaxed ${
                        m.auteur_type === 'medecin'
                          ? 'bg-gradient-to-br from-primary to-primary-light text-white rounded-2xl rounded-br-md shadow-sm'
                          : 'bg-white text-slate-800 rounded-2xl rounded-bl-md shadow-sm border border-slate-100'
                      }`}>
                        <p>{m.contenu}</p>
                        <p className={`text-[10px] mt-1.5 ${m.auteur_type === 'medecin' ? 'text-emerald-200' : 'text-slate-300'}`}>
                          {new Date(m.created_at).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
                <form onSubmit={sendMessage} className="p-4 bg-white border-t border-slate-100 flex gap-3">
                  <input
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    placeholder="Ecrivez votre message..."
                    className="flex-1 px-4 py-3 rounded-xl border border-slate-200 text-sm bg-slate-50 focus:bg-white focus:border-primary focus:ring-2 focus:ring-primary-100 outline-none transition-all"
                  />
                  <button type="submit"
                    className="px-4 py-3 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl hover:shadow-lg hover:shadow-primary/25 transition-all duration-300">
                    <Send size={16} />
                  </button>
                </form>
              </>
            ) : (
              <div className="flex-1 flex items-center justify-center">
                <div className="text-center">
                  <div className="w-20 h-20 rounded-2xl bg-slate-100 flex items-center justify-center mx-auto mb-4">
                    <MessageSquare size={36} className="text-slate-200" />
                  </div>
                  <p className="text-sm text-slate-400">Selectionnez une conversation</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

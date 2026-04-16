import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Patients from './pages/Patients';
import PatientsRisque from './pages/PatientsRisque';
import RendezVous from './pages/RendezVous';
import Alertes from './pages/Alertes';
import Messages from './pages/Messages';
import Rappels from './pages/Rappels';
import Questionnaires from './pages/Questionnaires';
import Modeles from './pages/Modeles';
import Notations from './pages/Notations';
import Campagnes from './pages/Campagnes';
import Etablissements from './pages/Etablissements';
import Statistiques from './pages/Statistiques';
import QRCodePage from './pages/QRCode';
import AdminMedecins from './pages/AdminMedecins';
import AdminStats from './pages/AdminStats';

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route element={<Layout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/patients" element={<Patients />} />
            <Route path="/patients-risque" element={<PatientsRisque />} />
            <Route path="/rendezvous" element={<RendezVous />} />
            <Route path="/alertes" element={<Alertes />} />
            <Route path="/messages" element={<Messages />} />
            <Route path="/rappels" element={<Rappels />} />
            <Route path="/questionnaires" element={<Questionnaires />} />
            <Route path="/modeles" element={<Modeles />} />
            <Route path="/notations" element={<Notations />} />
            <Route path="/statistiques" element={<Statistiques />} />
            <Route path="/qrcode" element={<QRCodePage />} />
            <Route path="/campagnes" element={<Campagnes />} />
            <Route path="/etablissements" element={<Etablissements />} />
            <Route path="/admin/medecins" element={<AdminMedecins />} />
            <Route path="/admin/stats" element={<AdminStats />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

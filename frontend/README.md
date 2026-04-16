# SuiviBF — Frontend

Dashboard web medecin et administrateur pour le suivi post-consultation.

## Stack

- **React 19** + TypeScript
- **Vite** — build tool
- **Tailwind CSS** — styling (theme vert emeraude `#10B981`)
- **Recharts** — graphiques statistiques
- **Lucide React** — icones
- **Axios** — client HTTP
- **React Router** — navigation SPA

## Installation

```bash
npm install
npm run dev
# → http://localhost:5173
```

## Pages (16)

| Page | Route | Description |
|------|-------|-------------|
| Login | `/login` | Connexion / inscription medecin |
| Dashboard | `/` | KPIs, banniere alertes, stats |
| Patients | `/patients` | Liste, recherche, ajout |
| Patients a risque | `/patients-risque` | Criteres automatiques |
| Rendez-vous | `/rendezvous` | CRUD + filtres statut |
| Alertes | `/alertes` | 3 niveaux, actions traitement |
| Messages | `/messages` | Chat medecin-patient |
| Rappels | `/rappels` | Gestion medicaments |
| Questionnaires | `/questionnaires` | Envoi + reponses |
| Modeles suivi | `/modeles` | Templates reutilisables |
| Notations | `/notations` | Notes moyennes |
| Statistiques | `/statistiques` | Graphiques Recharts + export CSV |
| QR Code | `/qrcode` | Generation liaison patient |
| Gestion medecins | `/admin/medecins` | CRUD comptes (admin) |
| Stats etablissement | `/admin/stats` | KPIs globaux (admin) |
| Campagnes | `/campagnes` | Rappels groupes (admin) |
| Etablissements | `/etablissements` | Hopitaux, cliniques, CSPS |

## Design

- Theme clair, couleur primaire **vert emeraude adouci** (`#10B981`)
- Sidebar gradient fonce avec navigation role-based (medecin vs admin)
- Cards `rounded-2xl`, ombres douces, gradients subtils
- Inputs `rounded-xl` avec transitions focus
- Responsive (sidebar collapse sur mobile)

## Structure

```
src/
├── components/
│   ├── Layout.tsx      # Protected layout + Outlet
│   ├── Sidebar.tsx     # Navigation role-based
│   └── StatCard.tsx    # KPI card
├── context/
│   └── AuthContext.tsx  # JWT auth state
├── lib/
│   └── api.ts          # Axios + interceptors
├── pages/              # 16 pages
├── App.tsx             # Routes
├── main.tsx            # Entry point
└── index.css           # Tailwind + theme
```

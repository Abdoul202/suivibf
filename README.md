# SuiviBF

**Systeme de suivi post-consultation medical — Burkina Faso**

Plateforme qui connecte medecins et patients apres la consultation. Rappels de rendez-vous, alertes de complications en temps reel, messagerie securisee, rappels de medicaments, questionnaires de suivi — avec fallback SMS pour les patients sans smartphone.

> SuiviBF ne remplace pas les systemes d'information hospitaliers. Il couvre uniquement la communication post-consultation.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  App Patient     │     │    Backend API    │     │ Dashboard Web   │
│  Flutter (mobile)│◄───►│    FastAPI        │◄───►│ React + TS      │
│  (phase 2)       │     │    PostgreSQL     │     │ Medecin + Admin │
└────────┬────────┘     │    WebSocket      │     └─────────────────┘
         │              │    JWT + OTP      │
         │              └───────┬──────────┘
    ┌────▼────┐          ┌──────▼──────┐
    │  FCM    │          │  SMS API    │
    │  Push   │          │  Orange BF  │
    └─────────┘          └─────────────┘
```

## Fonctionnalites (25)

### Module Medecin (web)
- Tableau de bord avec KPIs (patients, alertes, RDV, messages)
- Gestion patients + recherche + QR code liaison
- Patients a risque (criteres automatiques)
- Planification de rendez-vous + modeles de suivi
- Alertes de complication temps reel (WebSocket)
- Messagerie securisee medecin-patient
- Rappels de medicaments configures
- Questionnaires de suivi dynamiques
- Statistiques avec graphiques Recharts
- Export CSV (patients, RDV, questionnaires)
- Transfert de suivi entre medecins
- Notations anonymes des consultations

### Module Admin (web)
- Gestion des comptes medecins (CRUD + activer/desactiver)
- Statistiques globales etablissement
- Campagnes de rappel groupees (push + SMS)
- Gestion des etablissements

### Module Patient (mobile — phase 2)
- Inscription par QR code + OTP SMS
- Rappels RDV et medicaments (push + SMS)
- Alerte de complication (3 niveaux)
- Messagerie securisee
- Questionnaires de suivi
- Mode hors-ligne + multilingue (francais, moore)

## Stack technique

| Composant | Technologie |
|-----------|------------|
| Backend | FastAPI, SQLAlchemy 2.0 async, Pydantic v2 |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Recharts |
| Base de donnees | PostgreSQL (prod), SQLite (dev) |
| Auth | JWT + bcrypt (medecin), OTP SMS (patient) |
| Temps reel | WebSocket |
| SMS | Orange BF API (mock en dev) |
| Mobile | Flutter (phase 2) |
| Deploiement | Docker Compose, Render, Vercel |

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python seed.py        # Cree les tables + donnees de demo
uvicorn app.main:app --reload
# → http://localhost:8000
# → Swagger: http://localhost:8000/docs
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

### 3. Comptes de demo

| Role | Email | Mot de passe |
|------|-------|-------------|
| Admin | `admin@suivibf.bf` | `admin123` |
| Medecin | `kone@suivibf.bf` | `medecin123` |
| Medecin | `traore@suivibf.bf` | `medecin123` |

### 4. Docker

```bash
docker compose up --build
# → Frontend: http://localhost
# → Backend: http://localhost:8000
```

## API

64 endpoints REST organises en 18 routers :

| Groupe | Endpoints | Auth |
|--------|-----------|------|
| `/api/auth` | register, login, OTP, refresh | Public |
| `/api/patients` | CRUD + link + search | Medecin |
| `/api/rendezvous` | CRUD + statut | Medecin |
| `/api/alertes` | list + update statut | Medecin |
| `/api/messages` | send + list + mark read | Medecin |
| `/api/rappels` | CRUD medicaments | Medecin |
| `/api/questionnaires` | CRUD + submit reponses | Medecin |
| `/api/modeles` | CRUD templates suivi | Medecin |
| `/api/notations` | create + stats | Public |
| `/api/stats` | dashboard KPIs | Medecin |
| `/api/statistiques` | graphiques medecin + admin | Medecin/Admin |
| `/api/patients-risque` | liste patients a risque | Medecin |
| `/api/export` | CSV (patients, RDV, questionnaires) | Medecin |
| `/api/qrcode` | generation + link | Medecin |
| `/api/transfert` | transfert patient | Medecin |
| `/api/medecins` | CRUD comptes | Admin |
| `/api/campagnes` | CRUD campagnes | Admin |
| `/api/etablissements` | CRUD etablissements | Admin (write) |
| `/ws/alertes` | WebSocket temps reel | JWT token |

## Modeles de suivi pre-configures

6 protocoles disponibles :
- Post-chirurgie standard
- Suivi grossesse (prenatal)
- Diabete type 2
- Tuberculose (DOTS)
- Paludisme grave
- Vaccination enfant (PEV Burkina)

## Structure

```
suivibf/
├── backend/
│   ├── app/
│   │   ├── auth/          # JWT, bcrypt, OTP, dependencies
│   │   ├── models/        # 12 modeles SQLAlchemy
│   │   ├── schemas/       # Pydantic request/response
│   │   ├── routes/        # 18 routers (64 endpoints)
│   │   ├── config.py      # Pydantic settings
│   │   ├── database.py    # Async engine + session
│   │   └── main.py        # FastAPI app + lifespan
│   ├── seed.py            # Donnees de demo
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/    # Layout, Sidebar, StatCard
│   │   ├── context/       # AuthContext
│   │   ├── lib/           # Axios API client
│   │   └── pages/         # 16 pages
│   ├── vercel.json
│   └── Dockerfile
├── docs/
│   └── cahier-des-charges.md
├── docker-compose.yml
└── render.yaml
```

## Auteur

**OUEDRAOGO Abdoulaye** — Etudiant en informatique et securite, Burkina Faso

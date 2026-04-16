# SuiviBF — Backend

API REST FastAPI pour le systeme de suivi post-consultation medical.

## Stack

- **FastAPI** — framework async ASGI
- **SQLAlchemy 2.0** — ORM async avec `mapped_column`
- **Pydantic v2** — validation et serialisation
- **python-jose** — JWT tokens
- **passlib/bcrypt** — hashage mots de passe
- **PostgreSQL** (prod) / **SQLite** (dev)

## Installation

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload
```

## Base de donnees

12 modeles : `Etablissement`, `Medecin`, `Patient`, `LiaisonMedecinPatient`, `RendezVous`, `Alerte`, `Message`, `RappelMedicament`, `Questionnaire`, `ModeleSuivi`, `Notation`, `Campagne`

## Auth

- **Medecin/Admin** : email + mot de passe → JWT Bearer (24h) + refresh token (30j)
- **Patient** : telephone → OTP SMS 6 chiffres (5 min)
- Dependencies : `get_current_medecin`, `require_admin`

## API — 64 endpoints, 18 routers

```
POST   /api/auth/register
POST   /api/auth/login
POST   /api/auth/otp/request
POST   /api/auth/otp/verify
POST   /api/auth/refresh

GET    /api/patients/
POST   /api/patients/
GET    /api/patients/{id}
PATCH  /api/patients/{id}
POST   /api/patients/link

GET    /api/rendezvous/
POST   /api/rendezvous/
PATCH  /api/rendezvous/{id}
DELETE /api/rendezvous/{id}

GET    /api/alertes/
GET    /api/alertes/count
PATCH  /api/alertes/{id}

GET    /api/messages/liaison/{id}
POST   /api/messages/
PATCH  /api/messages/{id}/read

GET    /api/rappels/
POST   /api/rappels/
PATCH  /api/rappels/{id}
DELETE /api/rappels/{id}

GET    /api/questionnaires/
POST   /api/questionnaires/
POST   /api/questionnaires/{id}/reponses

GET    /api/modeles/
POST   /api/modeles/
DELETE /api/modeles/{id}

POST   /api/notations/
GET    /api/notations/stats

GET    /api/stats/dashboard
GET    /api/statistiques/medecin
GET    /api/statistiques/admin

GET    /api/patients-risque/

GET    /api/export/patients
GET    /api/export/rendezvous
GET    /api/export/questionnaires

POST   /api/qrcode/generate
POST   /api/qrcode/link/{token}

POST   /api/transfert/

GET    /api/medecins/         (admin)
POST   /api/medecins/         (admin)
PATCH  /api/medecins/{id}     (admin)
PATCH  /api/medecins/{id}/toggle (admin)

GET    /api/campagnes/        (admin)
POST   /api/campagnes/        (admin)
PATCH  /api/campagnes/{id}    (admin)
DELETE /api/campagnes/{id}    (admin)

GET    /api/etablissements/
POST   /api/etablissements/   (admin)
PATCH  /api/etablissements/{id} (admin)

WS     /ws/alertes?token=...

GET    /api/health
```

## Variables d'environnement

```
DATABASE_URL=sqlite+aiosqlite:///./suivibf.db
SECRET_KEY=dev-secret-change-in-production
DEBUG=true
SMS_PROVIDER=mock
```

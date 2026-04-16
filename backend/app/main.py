"""SuiviBF - FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, async_session, Base
from app.routes import all_routers

logger = logging.getLogger(__name__)


async def _seed_if_empty():
    """Run seed data if database is empty (for Render ephemeral filesystem)."""
    from sqlalchemy import select, func
    from app.models.medecin import Medecin
    from app.auth.security import hash_password
    from app.models.etablissement import Etablissement

    async with async_session() as db:
        result = await db.execute(select(func.count(Medecin.id)))
        if result.scalar() > 0:
            return

        logger.info("Empty database detected, seeding demo data...")
        etab = Etablissement(nom="CHU Yalgado Ouedraogo", type="hopital", adresse="Ouagadougou")
        db.add(etab)
        await db.flush()

        from app.models.patient import Patient
        from app.models.liaison import LiaisonMedecinPatient

        admin = Medecin(
            nom="Ouedraogo", prenom="Abdoul", specialite="Administrateur",
            service="Direction", email="admin@suivibf.bf",
            password_hash=hash_password("admin123"),
            telephone="+22670000001", etablissement_id=etab.id, role="admin",
        )
        dr = Medecin(
            nom="Kone", prenom="Ibrahim", specialite="Pediatrie",
            service="Pediatrie", email="kone@suivibf.bf",
            password_hash=hash_password("medecin123"),
            telephone="+22670000002", etablissement_id=etab.id,
        )
        db.add_all([admin, dr])
        await db.flush()

        patients_data = [
            ("Sawadogo", "Aminata", "+22676010101", "fr"),
            ("Ouedraogo", "Moussa", "+22676020202", "moore"),
            ("Kabore", "Fatoumata", "+22676030303", "fr"),
        ]
        patients = []
        for nom, prenom, tel, langue in patients_data:
            p = Patient(nom=nom, prenom=prenom, telephone=tel, langue=langue)
            db.add(p)
            patients.append(p)
        await db.flush()

        for p in patients:
            db.add(LiaisonMedecinPatient(patient_id=p.id, medecin_id=admin.id))

        await db.commit()
        logger.info("Seed complete: admin + 1 medecin + 3 patients")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await _seed_if_empty()
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="Systeme de suivi post-consultation medical - Burkina Faso",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://frontend-o03qu59wj-abdoul202s-projects.vercel.app",
        "https://frontend-rho-silk-62.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_origin_regex=r"https://.*\.vercel\.app",
)

for router in all_routers:
    app.include_router(router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "app": settings.app_name}

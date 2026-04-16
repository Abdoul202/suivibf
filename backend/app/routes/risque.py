"""Patients at risk routes (F17)."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient
from app.models.rendezvous import RendezVous
from app.models.alerte import Alerte
from app.models.questionnaire import Questionnaire

router = APIRouter(prefix="/api/patients-risque", tags=["risque"])


@router.get("/")
async def list_patients_at_risk(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    results = []

    # Get all active patients for this medecin
    liaisons = await db.execute(
        select(LiaisonMedecinPatient, Patient)
        .join(Patient, Patient.id == LiaisonMedecinPatient.patient_id)
        .where(LiaisonMedecinPatient.medecin_id == medecin.id, LiaisonMedecinPatient.actif)
    )

    for liaison, patient in liaisons.all():
        risks = []

        # 1. RDV rate sans report
        rdv_rates = await db.execute(
            select(func.count(RendezVous.id)).where(
                RendezVous.patient_id == patient.id,
                RendezVous.medecin_id == medecin.id,
                RendezVous.statut == "rate",
            )
        )
        count_rates = rdv_rates.scalar() or 0
        if count_rates > 0:
            risks.append({"type": "rdv_rate", "label": f"{count_rates} RDV rate(s)", "severity": "high"})

        # 2. Alerte non resolue depuis 24h
        alertes_old = await db.execute(
            select(func.count(Alerte.id)).where(
                Alerte.patient_id == patient.id,
                Alerte.medecin_id == medecin.id,
                Alerte.statut.in_(["en_attente", "vue"]),
                Alerte.created_at < now - timedelta(hours=24),
            )
        )
        count_alertes = alertes_old.scalar() or 0
        if count_alertes > 0:
            risks.append({"type": "alerte_non_traitee", "label": f"{count_alertes} alerte(s) > 24h", "severity": "critical"})

        # 3. Questionnaire sans reponse depuis 3 jours
        q_pending = await db.execute(
            select(func.count(Questionnaire.id)).where(
                Questionnaire.patient_id == patient.id,
                Questionnaire.medecin_id == medecin.id,
                Questionnaire.statut == "en_attente",
                Questionnaire.date_envoi < now - timedelta(days=3),
            )
        )
        count_q = q_pending.scalar() or 0
        if count_q > 0:
            risks.append({"type": "questionnaire_sans_reponse", "label": f"{count_q} questionnaire(s) sans reponse", "severity": "medium"})

        # 4. Aucun RDV planifie dans les 30 prochains jours
        rdv_futur = await db.execute(
            select(func.count(RendezVous.id)).where(
                RendezVous.patient_id == patient.id,
                RendezVous.medecin_id == medecin.id,
                RendezVous.statut.in_(["a_venir", "confirme"]),
                RendezVous.date_heure >= now,
                RendezVous.date_heure <= now + timedelta(days=30),
            )
        )
        if (rdv_futur.scalar() or 0) == 0:
            # Check if they had recent RDV (active patient with no follow-up)
            last_rdv = await db.execute(
                select(func.count(RendezVous.id)).where(
                    RendezVous.patient_id == patient.id,
                    RendezVous.medecin_id == medecin.id,
                )
            )
            if (last_rdv.scalar() or 0) > 0:
                risks.append({"type": "pas_de_suivi", "label": "Aucun RDV planifie", "severity": "medium"})

        if risks:
            # Sort by severity
            severity_order = {"critical": 0, "high": 1, "medium": 2}
            risks.sort(key=lambda r: severity_order.get(r["severity"], 3))
            results.append({
                "patient_id": patient.id,
                "nom": patient.nom,
                "prenom": patient.prenom,
                "telephone": patient.telephone,
                "risks": risks,
                "max_severity": risks[0]["severity"],
            })

    # Sort patients by severity
    severity_order = {"critical": 0, "high": 1, "medium": 2}
    results.sort(key=lambda r: severity_order.get(r["max_severity"], 3))
    return results

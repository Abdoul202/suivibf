"""Detailed statistics routes (F19 + F24)."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select, func, extract
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin, require_admin
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient
from app.models.rendezvous import RendezVous
from app.models.alerte import Alerte
from app.models.questionnaire import Questionnaire
from app.models.notation import Notation
from app.models.message import Message

router = APIRouter(prefix="/api/statistiques", tags=["statistiques"])


@router.get("/medecin")
async def stats_medecin(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)

    # RDV stats per month (last 6 months)
    rdv_monthly = []
    for i in range(5, -1, -1):
        month_start = (now - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if i > 0:
            month_end = (now - timedelta(days=30 * (i - 1))).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            month_end = now

        total = await db.execute(
            select(func.count(RendezVous.id)).where(
                RendezVous.medecin_id == medecin.id,
                RendezVous.date_heure >= month_start,
                RendezVous.date_heure < month_end,
            )
        )
        done = await db.execute(
            select(func.count(RendezVous.id)).where(
                RendezVous.medecin_id == medecin.id,
                RendezVous.date_heure >= month_start,
                RendezVous.date_heure < month_end,
                RendezVous.statut == "effectue",
            )
        )
        missed = await db.execute(
            select(func.count(RendezVous.id)).where(
                RendezVous.medecin_id == medecin.id,
                RendezVous.date_heure >= month_start,
                RendezVous.date_heure < month_end,
                RendezVous.statut == "rate",
            )
        )
        t, d, m = total.scalar() or 0, done.scalar() or 0, missed.scalar() or 0
        rdv_monthly.append({
            "mois": month_start.strftime("%b %Y"),
            "total": t, "effectues": d, "rates": m,
            "taux_presence": round(d / t * 100, 1) if t > 0 else 0,
        })

    # Alertes per month (last 6 months)
    alertes_monthly = []
    for i in range(5, -1, -1):
        month_start = (now - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if i > 0:
            month_end = (now - timedelta(days=30 * (i - 1))).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            month_end = now

        count = await db.execute(
            select(func.count(Alerte.id)).where(
                Alerte.medecin_id == medecin.id,
                Alerte.created_at >= month_start,
                Alerte.created_at < month_end,
            )
        )
        alertes_monthly.append({
            "mois": month_start.strftime("%b %Y"),
            "count": count.scalar() or 0,
        })

    # Questionnaire response rate
    q_total = await db.execute(
        select(func.count(Questionnaire.id)).where(Questionnaire.medecin_id == medecin.id)
    )
    q_done = await db.execute(
        select(func.count(Questionnaire.id)).where(
            Questionnaire.medecin_id == medecin.id, Questionnaire.statut == "rempli"
        )
    )
    qt, qd = q_total.scalar() or 0, q_done.scalar() or 0

    # Average response time for alerts (time between creation and treatment)
    avg_response = await db.execute(
        select(
            func.avg(func.julianday(Alerte.date_traitement) - func.julianday(Alerte.created_at))
        ).where(
            Alerte.medecin_id == medecin.id,
            Alerte.date_traitement.is_not(None),
        )
    )
    avg_days = avg_response.scalar()

    return {
        "rdv_mensuel": rdv_monthly,
        "alertes_mensuel": alertes_monthly,
        "questionnaires": {
            "total": qt, "remplis": qd,
            "taux_reponse": round(qd / qt * 100, 1) if qt > 0 else 0,
        },
        "delai_moyen_reponse_alertes_heures": round(avg_days * 24, 1) if avg_days else None,
    }


@router.get("/admin")
async def stats_admin(
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    # Total patients
    total_patients = await db.execute(select(func.count(Patient.id)).where(Patient.actif))

    # Total medecins actifs
    total_medecins = await db.execute(
        select(func.count(Medecin.id)).where(Medecin.actif, Medecin.role == "medecin")
    )

    # Global RDV rate
    now = datetime.now(timezone.utc)
    month_ago = now - timedelta(days=30)
    rdv_total = await db.execute(
        select(func.count(RendezVous.id)).where(
            RendezVous.date_heure >= month_ago, RendezVous.date_heure <= now,
        )
    )
    rdv_done = await db.execute(
        select(func.count(RendezVous.id)).where(
            RendezVous.date_heure >= month_ago, RendezVous.date_heure <= now,
            RendezVous.statut == "effectue",
        )
    )

    # Unresolved critical alerts
    alertes_crit = await db.execute(
        select(func.count(Alerte.id)).where(
            Alerte.niveau == "critique",
            Alerte.statut.in_(["en_attente", "vue"]),
        )
    )

    # Stats per medecin
    medecins_stats = []
    medecins_res = await db.execute(
        select(Medecin).where(Medecin.role == "medecin", Medecin.actif)
    )
    for med in medecins_res.scalars().all():
        p_count = await db.execute(
            select(func.count(LiaisonMedecinPatient.id)).where(
                LiaisonMedecinPatient.medecin_id == med.id, LiaisonMedecinPatient.actif
            )
        )
        r_total = await db.execute(
            select(func.count(RendezVous.id)).where(
                RendezVous.medecin_id == med.id,
                RendezVous.date_heure >= month_ago,
            )
        )
        r_done = await db.execute(
            select(func.count(RendezVous.id)).where(
                RendezVous.medecin_id == med.id,
                RendezVous.date_heure >= month_ago,
                RendezVous.statut == "effectue",
            )
        )
        rt, rd = r_total.scalar() or 0, r_done.scalar() or 0
        medecins_stats.append({
            "id": med.id, "nom": f"Dr. {med.prenom} {med.nom}",
            "specialite": med.specialite,
            "patients": p_count.scalar() or 0,
            "rdv_mois": rt,
            "taux_presence": round(rd / rt * 100, 1) if rt > 0 else 0,
        })

    rt_g, rd_g = rdv_total.scalar() or 0, rdv_done.scalar() or 0

    return {
        "patients_total": total_patients.scalar() or 0,
        "medecins_actifs": total_medecins.scalar() or 0,
        "taux_retour_global": round(rd_g / rt_g * 100, 1) if rt_g > 0 else 0,
        "alertes_critiques_non_traitees": alertes_crit.scalar() or 0,
        "medecins": medecins_stats,
    }

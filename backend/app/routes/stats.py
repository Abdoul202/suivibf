"""Dashboard statistics routes."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient
from app.models.rendezvous import RendezVous
from app.models.alerte import Alerte
from app.models.questionnaire import Questionnaire
from app.models.notation import Notation
from app.models.message import Message

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/dashboard")
async def dashboard_stats(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)

    # Total patients
    patients_count = await db.execute(
        select(func.count(LiaisonMedecinPatient.id)).where(
            LiaisonMedecinPatient.medecin_id == medecin.id,
            LiaisonMedecinPatient.actif,
        )
    )

    # RDV today
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    rdv_today = await db.execute(
        select(func.count(RendezVous.id)).where(
            RendezVous.medecin_id == medecin.id,
            RendezVous.date_heure >= today_start,
            RendezVous.date_heure < today_end,
        )
    )

    # Active alerts
    alertes_actives = await db.execute(
        select(func.count(Alerte.id)).where(
            Alerte.medecin_id == medecin.id,
            Alerte.statut.in_(["en_attente", "vue"]),
        )
    )

    # Critical alerts
    alertes_critiques = await db.execute(
        select(func.count(Alerte.id)).where(
            Alerte.medecin_id == medecin.id,
            Alerte.niveau == "critique",
            Alerte.statut.in_(["en_attente", "vue"]),
        )
    )

    # Pending questionnaires
    questionnaires_pending = await db.execute(
        select(func.count(Questionnaire.id)).where(
            Questionnaire.medecin_id == medecin.id,
            Questionnaire.statut == "en_attente",
        )
    )

    # Unread messages
    unread_msgs = await db.execute(
        select(func.count(Message.id))
        .join(LiaisonMedecinPatient, LiaisonMedecinPatient.id == Message.liaison_id)
        .where(
            LiaisonMedecinPatient.medecin_id == medecin.id,
            Message.auteur_type == "patient",
            Message.lu == False,
        )
    )

    # Average rating
    avg_note = await db.execute(
        select(func.avg(Notation.note))
        .join(RendezVous, RendezVous.id == Notation.rdv_id)
        .where(RendezVous.medecin_id == medecin.id)
    )

    # RDV compliance (effectue / total this week)
    rdv_week_total = await db.execute(
        select(func.count(RendezVous.id)).where(
            RendezVous.medecin_id == medecin.id,
            RendezVous.date_heure >= week_ago,
            RendezVous.date_heure <= now,
        )
    )
    rdv_week_done = await db.execute(
        select(func.count(RendezVous.id)).where(
            RendezVous.medecin_id == medecin.id,
            RendezVous.date_heure >= week_ago,
            RendezVous.date_heure <= now,
            RendezVous.statut == "effectue",
        )
    )

    total_w = rdv_week_total.scalar() or 0
    done_w = rdv_week_done.scalar() or 0
    avg = avg_note.scalar()

    return {
        "patients_total": patients_count.scalar() or 0,
        "rdv_aujourd_hui": rdv_today.scalar() or 0,
        "alertes_actives": alertes_actives.scalar() or 0,
        "alertes_critiques": alertes_critiques.scalar() or 0,
        "questionnaires_en_attente": questionnaires_pending.scalar() or 0,
        "messages_non_lus": unread_msgs.scalar() or 0,
        "note_moyenne": round(float(avg), 2) if avg else None,
        "taux_presence_semaine": round(done_w / total_w * 100, 1) if total_w > 0 else None,
    }

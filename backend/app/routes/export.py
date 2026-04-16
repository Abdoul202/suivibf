"""CSV export routes (F20)."""

import csv
import io

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient
from app.models.rendezvous import RendezVous
from app.models.questionnaire import Questionnaire

router = APIRouter(prefix="/api/export", tags=["export"])


def _csv_response(rows: list[dict], filename: str) -> StreamingResponse:
    if not rows:
        output = io.StringIO("Aucune donnee\n")
    else:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/patients")
async def export_patients(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Patient)
        .join(LiaisonMedecinPatient, LiaisonMedecinPatient.patient_id == Patient.id)
        .where(LiaisonMedecinPatient.medecin_id == medecin.id, LiaisonMedecinPatient.actif)
    )
    rows = [
        {"id": p.id, "nom": p.nom, "prenom": p.prenom, "telephone": p.telephone,
         "langue": p.langue, "actif": p.actif, "inscrit_le": str(p.created_at)}
        for p in result.scalars().all()
    ]
    return _csv_response(rows, "patients.csv")


@router.get("/rendezvous")
async def export_rendezvous(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(RendezVous).where(RendezVous.medecin_id == medecin.id)
        .order_by(RendezVous.date_heure.desc())
    )
    rows = [
        {"id": r.id, "patient_id": r.patient_id, "date_heure": str(r.date_heure),
         "motif": r.motif, "statut": r.statut, "cree_le": str(r.created_at)}
        for r in result.scalars().all()
    ]
    return _csv_response(rows, "rendezvous.csv")


@router.get("/questionnaires")
async def export_questionnaires(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Questionnaire).where(Questionnaire.medecin_id == medecin.id)
        .order_by(Questionnaire.date_envoi.desc())
    )
    rows = [
        {"id": q.id, "patient_id": q.patient_id, "titre": q.titre,
         "statut": q.statut, "date_envoi": str(q.date_envoi),
         "date_reponse": str(q.date_reponse) if q.date_reponse else "",
         "reponses": str(q.reponses) if q.reponses else ""}
        for q in result.scalars().all()
    ]
    return _csv_response(rows, "questionnaires.csv")

"""Patient transfer routes (F21)."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient

router = APIRouter(prefix="/api/transfert", tags=["transfert"])


class TransferRequest(BaseModel):
    patient_id: int
    nouveau_medecin_id: int


@router.post("/")
async def transfer_patient(
    data: TransferRequest,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    """Transfer a patient's follow-up to another doctor."""
    # Verify current doctor has the patient
    liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == data.patient_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
            LiaisonMedecinPatient.actif,
        )
    )
    if not liaison.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Patient non trouve dans votre liste")

    # Verify target doctor exists
    target = await db.execute(select(Medecin).where(Medecin.id == data.nouveau_medecin_id, Medecin.actif))
    target_med = target.scalar_one_or_none()
    if not target_med:
        raise HTTPException(status_code=404, detail="Medecin destinataire introuvable")

    if data.nouveau_medecin_id == medecin.id:
        raise HTTPException(status_code=400, detail="Impossible de transferer a vous-meme")

    # Create or reactivate liaison with new doctor
    existing = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == data.patient_id,
            LiaisonMedecinPatient.medecin_id == data.nouveau_medecin_id,
        )
    )
    new_liaison = existing.scalar_one_or_none()
    if new_liaison:
        new_liaison.actif = True
    else:
        db.add(LiaisonMedecinPatient(
            patient_id=data.patient_id, medecin_id=data.nouveau_medecin_id
        ))

    # Deactivate current liaison
    old_liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == data.patient_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
        )
    )
    old = old_liaison.scalar_one()
    old.actif = False

    await db.commit()
    return {
        "status": "ok",
        "message": f"Patient transfere a Dr. {target_med.prenom} {target_med.nom}",
    }

"""QR Code generation routes (F22)."""

import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient

router = APIRouter(prefix="/api/qrcode", tags=["qrcode"])

# In-memory store for QR tokens (production: use Redis)
_qr_store: dict[str, tuple[int, datetime]] = {}


@router.post("/generate")
async def generate_qr(
    medecin: Medecin = Depends(get_current_medecin),
):
    """Generate a unique QR token for patient linking (valid 15 min)."""
    token = secrets.token_urlsafe(32)
    expiry = datetime.now(timezone.utc) + timedelta(minutes=15)
    _qr_store[token] = (medecin.id, expiry)

    # Clean expired tokens
    now = datetime.now(timezone.utc)
    expired = [k for k, (_, exp) in _qr_store.items() if exp < now]
    for k in expired:
        _qr_store.pop(k, None)

    return {
        "token": token,
        "medecin_id": medecin.id,
        "medecin_nom": f"Dr. {medecin.prenom} {medecin.nom}",
        "expires_at": expiry.isoformat(),
        "qr_data": f"suivibf://link?token={token}",
    }


@router.post("/link/{token}")
async def link_via_qr(
    token: str,
    patient_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Patient scans QR to link with doctor."""
    entry = _qr_store.get(token)
    if not entry:
        raise HTTPException(status_code=400, detail="QR code invalide ou expire")

    medecin_id, expiry = entry
    if datetime.now(timezone.utc) > expiry:
        _qr_store.pop(token, None)
        raise HTTPException(status_code=400, detail="QR code expire")

    # Check patient exists
    patient = await db.execute(select(Patient).where(Patient.id == patient_id))
    if not patient.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Patient introuvable")

    # Create or reactivate liaison
    existing = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == patient_id,
            LiaisonMedecinPatient.medecin_id == medecin_id,
        )
    )
    liaison = existing.scalar_one_or_none()
    if liaison:
        liaison.actif = True
    else:
        db.add(LiaisonMedecinPatient(patient_id=patient_id, medecin_id=medecin_id))

    _qr_store.pop(token, None)  # Single use
    await db.commit()
    return {"status": "ok", "message": "Patient lie avec succes"}

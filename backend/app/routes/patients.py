"""Patient routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.models.liaison import LiaisonMedecinPatient
from app.schemas.patient import PatientCreate, PatientRead, PatientUpdate
from app.schemas.liaison import LiaisonCreate, LiaisonRead

router = APIRouter(prefix="/api/patients", tags=["patients"])


@router.get("/", response_model=list[PatientRead])
async def list_patients(
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    search: str = "",
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Patient)
        .join(LiaisonMedecinPatient, LiaisonMedecinPatient.patient_id == Patient.id)
        .where(LiaisonMedecinPatient.medecin_id == medecin.id, LiaisonMedecinPatient.actif)
    )
    if search:
        query = query.where(
            (Patient.nom.ilike(f"%{search}%")) | (Patient.prenom.ilike(f"%{search}%"))
        )
    query = query.order_by(Patient.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/count")
async def count_patients(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(func.count(Patient.id))
        .join(LiaisonMedecinPatient, LiaisonMedecinPatient.patient_id == Patient.id)
        .where(LiaisonMedecinPatient.medecin_id == medecin.id, LiaisonMedecinPatient.actif)
    )
    return {"count": result.scalar()}


@router.post("/", response_model=PatientRead, status_code=201)
async def create_patient(
    data: PatientCreate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(Patient).where(Patient.telephone == data.telephone))
    patient = existing.scalar_one_or_none()

    if patient is None:
        patient = Patient(**data.model_dump())
        db.add(patient)
        await db.flush()

    # Create liaison
    existing_liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == patient.id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
        )
    )
    liaison = existing_liaison.scalar_one_or_none()
    if liaison:
        if not liaison.actif:
            liaison.actif = True
    else:
        db.add(LiaisonMedecinPatient(patient_id=patient.id, medecin_id=medecin.id))

    await db.commit()
    await db.refresh(patient)
    return patient


@router.get("/{patient_id}", response_model=PatientRead)
async def get_patient(
    patient_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == patient_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
            LiaisonMedecinPatient.actif,
        )
    )
    if not liaison.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Patient non trouve")

    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    return result.scalar_one()


@router.patch("/{patient_id}", response_model=PatientRead)
async def update_patient(
    patient_id: int,
    data: PatientUpdate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == patient_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
            LiaisonMedecinPatient.actif,
        )
    )
    if not liaison.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Patient non trouve")

    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one()
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(patient, k, v)
    await db.commit()
    await db.refresh(patient)
    return patient


@router.post("/link", response_model=LiaisonRead, status_code=201)
async def link_patient(
    data: LiaisonCreate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    """Link an existing patient to this doctor (e.g. via QR code scan)."""
    patient = await db.execute(select(Patient).where(Patient.id == data.patient_id))
    if not patient.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Patient introuvable")

    existing = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.patient_id == data.patient_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
        )
    )
    liaison = existing.scalar_one_or_none()
    if liaison:
        liaison.actif = True
    else:
        liaison = LiaisonMedecinPatient(patient_id=data.patient_id, medecin_id=medecin.id)
        db.add(liaison)

    await db.commit()
    await db.refresh(liaison)
    return liaison

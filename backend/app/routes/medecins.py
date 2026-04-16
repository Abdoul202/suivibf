"""Medecin management routes (admin)."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import require_admin, hash_password
from app.models.medecin import Medecin
from app.schemas.medecin import MedecinRead, MedecinUpdate
from app.schemas.auth import RegisterMedecin

router = APIRouter(prefix="/api/medecins", tags=["medecins"])


@router.get("/", response_model=list[MedecinRead])
async def list_medecins(
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    query = select(Medecin).order_by(Medecin.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=MedecinRead, status_code=201)
async def create_medecin(
    data: RegisterMedecin,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(Medecin).where(Medecin.email == data.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email deja utilise")

    medecin = Medecin(
        nom=data.nom, prenom=data.prenom, email=data.email,
        password_hash=hash_password(data.password),
        specialite=data.specialite, service=data.service,
        telephone=data.telephone, etablissement_id=data.etablissement_id,
    )
    db.add(medecin)
    await db.commit()
    await db.refresh(medecin)
    return medecin


@router.patch("/{medecin_id}", response_model=MedecinRead)
async def update_medecin(
    medecin_id: int,
    data: MedecinUpdate,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Medecin).where(Medecin.id == medecin_id))
    medecin = result.scalar_one_or_none()
    if not medecin:
        raise HTTPException(status_code=404, detail="Medecin non trouve")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(medecin, k, v)
    await db.commit()
    await db.refresh(medecin)
    return medecin


@router.patch("/{medecin_id}/toggle", response_model=MedecinRead)
async def toggle_medecin(
    medecin_id: int,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Medecin).where(Medecin.id == medecin_id))
    medecin = result.scalar_one_or_none()
    if not medecin:
        raise HTTPException(status_code=404, detail="Medecin non trouve")
    medecin.actif = not medecin.actif
    await db.commit()
    await db.refresh(medecin)
    return medecin

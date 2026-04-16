"""RendezVous routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.rendezvous import RendezVous
from app.schemas.rendezvous import RendezVousCreate, RendezVousRead, RendezVousUpdate

router = APIRouter(prefix="/api/rendezvous", tags=["rendezvous"])


@router.get("/", response_model=list[RendezVousRead])
async def list_rendezvous(
    patient_id: int | None = None,
    statut: str | None = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    query = select(RendezVous).where(RendezVous.medecin_id == medecin.id)
    if patient_id:
        query = query.where(RendezVous.patient_id == patient_id)
    if statut:
        query = query.where(RendezVous.statut == statut)
    query = query.order_by(RendezVous.date_heure.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=RendezVousRead, status_code=201)
async def create_rendezvous(
    data: RendezVousCreate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    rdv = RendezVous(medecin_id=medecin.id, **data.model_dump())
    db.add(rdv)
    await db.commit()
    await db.refresh(rdv)
    return rdv


@router.get("/{rdv_id}", response_model=RendezVousRead)
async def get_rendezvous(
    rdv_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(RendezVous).where(RendezVous.id == rdv_id, RendezVous.medecin_id == medecin.id)
    )
    rdv = result.scalar_one_or_none()
    if not rdv:
        raise HTTPException(status_code=404, detail="Rendez-vous non trouve")
    return rdv


@router.patch("/{rdv_id}", response_model=RendezVousRead)
async def update_rendezvous(
    rdv_id: int,
    data: RendezVousUpdate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(RendezVous).where(RendezVous.id == rdv_id, RendezVous.medecin_id == medecin.id)
    )
    rdv = result.scalar_one_or_none()
    if not rdv:
        raise HTTPException(status_code=404, detail="Rendez-vous non trouve")

    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(rdv, k, v)
    await db.commit()
    await db.refresh(rdv)
    return rdv


@router.delete("/{rdv_id}", status_code=204)
async def delete_rendezvous(
    rdv_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(RendezVous).where(RendezVous.id == rdv_id, RendezVous.medecin_id == medecin.id)
    )
    rdv = result.scalar_one_or_none()
    if not rdv:
        raise HTTPException(status_code=404, detail="Rendez-vous non trouve")
    await db.delete(rdv)
    await db.commit()

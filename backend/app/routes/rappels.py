"""RappelMedicament routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.rappel_medicament import RappelMedicament
from app.schemas.rappel import RappelCreate, RappelRead, RappelUpdate

router = APIRouter(prefix="/api/rappels", tags=["rappels"])


@router.get("/", response_model=list[RappelRead])
async def list_rappels(
    patient_id: int | None = None,
    actif: bool | None = True,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    query = select(RappelMedicament).where(RappelMedicament.medecin_id == medecin.id)
    if patient_id:
        query = query.where(RappelMedicament.patient_id == patient_id)
    if actif is not None:
        query = query.where(RappelMedicament.actif == actif)
    query = query.order_by(RappelMedicament.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=RappelRead, status_code=201)
async def create_rappel(
    data: RappelCreate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    rappel = RappelMedicament(medecin_id=medecin.id, **data.model_dump())
    db.add(rappel)
    await db.commit()
    await db.refresh(rappel)
    return rappel


@router.patch("/{rappel_id}", response_model=RappelRead)
async def update_rappel(
    rappel_id: int,
    data: RappelUpdate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(RappelMedicament).where(
            RappelMedicament.id == rappel_id, RappelMedicament.medecin_id == medecin.id
        )
    )
    rappel = result.scalar_one_or_none()
    if not rappel:
        raise HTTPException(status_code=404, detail="Rappel non trouve")

    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(rappel, k, v)
    await db.commit()
    await db.refresh(rappel)
    return rappel


@router.delete("/{rappel_id}", status_code=204)
async def delete_rappel(
    rappel_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(RappelMedicament).where(
            RappelMedicament.id == rappel_id, RappelMedicament.medecin_id == medecin.id
        )
    )
    rappel = result.scalar_one_or_none()
    if not rappel:
        raise HTTPException(status_code=404, detail="Rappel non trouve")
    await db.delete(rappel)
    await db.commit()

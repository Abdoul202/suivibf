"""Campagne routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import require_admin
from app.models.medecin import Medecin
from app.models.campagne import Campagne
from app.schemas.campagne import CampagneCreate, CampagneRead, CampagneUpdate

router = APIRouter(prefix="/api/campagnes", tags=["campagnes"])


@router.get("/", response_model=list[CampagneRead])
async def list_campagnes(
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    query = select(Campagne).order_by(Campagne.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=CampagneRead, status_code=201)
async def create_campagne(
    data: CampagneCreate,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    campagne = Campagne(admin_id=admin.id, **data.model_dump())
    if data.date_envoi:
        campagne.statut = "planifie"
    db.add(campagne)
    await db.commit()
    await db.refresh(campagne)
    return campagne


@router.patch("/{campagne_id}", response_model=CampagneRead)
async def update_campagne(
    campagne_id: int,
    data: CampagneUpdate,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Campagne).where(Campagne.id == campagne_id))
    campagne = result.scalar_one_or_none()
    if not campagne:
        raise HTTPException(status_code=404, detail="Campagne non trouvee")

    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(campagne, k, v)
    await db.commit()
    await db.refresh(campagne)
    return campagne


@router.delete("/{campagne_id}", status_code=204)
async def delete_campagne(
    campagne_id: int,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Campagne).where(Campagne.id == campagne_id))
    campagne = result.scalar_one_or_none()
    if not campagne:
        raise HTTPException(status_code=404, detail="Campagne non trouvee")
    await db.delete(campagne)
    await db.commit()

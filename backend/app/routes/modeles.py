"""ModeleSuivi routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.modele_suivi import ModeleSuivi
from app.schemas.modele_suivi import ModeleSuiviCreate, ModeleSuiviRead

router = APIRouter(prefix="/api/modeles", tags=["modeles_suivi"])


@router.get("/", response_model=list[ModeleSuiviRead])
async def list_modeles(
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    # Show system templates (medecin_id=None) + own templates
    query = (
        select(ModeleSuivi)
        .where(or_(ModeleSuivi.medecin_id.is_(None), ModeleSuivi.medecin_id == medecin.id))
        .order_by(ModeleSuivi.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=ModeleSuiviRead, status_code=201)
async def create_modele(
    data: ModeleSuiviCreate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    modele = ModeleSuivi(medecin_id=medecin.id, **data.model_dump())
    db.add(modele)
    await db.commit()
    await db.refresh(modele)
    return modele


@router.get("/{modele_id}", response_model=ModeleSuiviRead)
async def get_modele(
    modele_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ModeleSuivi).where(
            ModeleSuivi.id == modele_id,
            or_(ModeleSuivi.medecin_id.is_(None), ModeleSuivi.medecin_id == medecin.id),
        )
    )
    modele = result.scalar_one_or_none()
    if not modele:
        raise HTTPException(status_code=404, detail="Modele non trouve")
    return modele


@router.delete("/{modele_id}", status_code=204)
async def delete_modele(
    modele_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ModeleSuivi).where(
            ModeleSuivi.id == modele_id, ModeleSuivi.medecin_id == medecin.id
        )
    )
    modele = result.scalar_one_or_none()
    if not modele:
        raise HTTPException(status_code=404, detail="Modele non trouve")
    await db.delete(modele)
    await db.commit()

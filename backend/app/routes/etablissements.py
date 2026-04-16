"""Etablissement routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin, require_admin
from app.models.medecin import Medecin
from app.models.etablissement import Etablissement
from app.schemas.etablissement import EtablissementCreate, EtablissementRead, EtablissementUpdate

router = APIRouter(prefix="/api/etablissements", tags=["etablissements"])


@router.get("/", response_model=list[EtablissementRead])
async def list_etablissements(
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    query = select(Etablissement).order_by(Etablissement.nom).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=EtablissementRead, status_code=201)
async def create_etablissement(
    data: EtablissementCreate,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    etab = Etablissement(**data.model_dump())
    db.add(etab)
    await db.commit()
    await db.refresh(etab)
    return etab


@router.patch("/{etab_id}", response_model=EtablissementRead)
async def update_etablissement(
    etab_id: int,
    data: EtablissementUpdate,
    admin: Medecin = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Etablissement).where(Etablissement.id == etab_id))
    etab = result.scalar_one_or_none()
    if not etab:
        raise HTTPException(status_code=404, detail="Etablissement non trouve")

    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(etab, k, v)
    await db.commit()
    await db.refresh(etab)
    return etab

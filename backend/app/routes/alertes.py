"""Alerte routes."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.alerte import Alerte
from app.schemas.alerte import AlerteRead, AlerteUpdate

router = APIRouter(prefix="/api/alertes", tags=["alertes"])


@router.get("/", response_model=list[AlerteRead])
async def list_alertes(
    statut: str | None = None,
    niveau: str | None = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    query = select(Alerte).where(Alerte.medecin_id == medecin.id)
    if statut:
        query = query.where(Alerte.statut == statut)
    if niveau:
        query = query.where(Alerte.niveau == niveau)
    query = query.order_by(Alerte.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/count")
async def count_alertes(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(func.count(Alerte.id)).where(
            Alerte.medecin_id == medecin.id,
            Alerte.statut.in_(["en_attente", "vue"]),
        )
    )
    return {"count": result.scalar()}


@router.get("/{alerte_id}", response_model=AlerteRead)
async def get_alerte(
    alerte_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Alerte).where(Alerte.id == alerte_id, Alerte.medecin_id == medecin.id)
    )
    alerte = result.scalar_one_or_none()
    if not alerte:
        raise HTTPException(status_code=404, detail="Alerte non trouvee")
    return alerte


@router.patch("/{alerte_id}", response_model=AlerteRead)
async def update_alerte(
    alerte_id: int,
    data: AlerteUpdate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Alerte).where(Alerte.id == alerte_id, Alerte.medecin_id == medecin.id)
    )
    alerte = result.scalar_one_or_none()
    if not alerte:
        raise HTTPException(status_code=404, detail="Alerte non trouvee")

    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(alerte, k, v)
    if data.statut == "traitee":
        alerte.date_traitement = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(alerte)
    return alerte

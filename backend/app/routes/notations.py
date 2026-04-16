"""Notation routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.notation import Notation
from app.models.rendezvous import RendezVous
from app.schemas.notation import NotationCreate, NotationRead

router = APIRouter(prefix="/api/notations", tags=["notations"])


@router.post("/", response_model=NotationRead, status_code=201)
async def create_notation(
    data: NotationCreate,
    db: AsyncSession = Depends(get_db),
):
    """Anonymous rating - no auth required."""
    rdv = await db.execute(select(RendezVous).where(RendezVous.id == data.rdv_id))
    if not rdv.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Rendez-vous non trouve")

    existing = await db.execute(select(Notation).where(Notation.rdv_id == data.rdv_id))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Ce rendez-vous a deja ete note")

    notation = Notation(**data.model_dump())
    db.add(notation)
    await db.commit()
    await db.refresh(notation)
    return notation


@router.get("/stats")
async def notation_stats(
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(
            func.count(Notation.id).label("total"),
            func.avg(Notation.note).label("moyenne"),
        )
        .join(RendezVous, RendezVous.id == Notation.rdv_id)
        .where(RendezVous.medecin_id == medecin.id)
    )
    row = result.one()
    return {
        "total_notations": row.total or 0,
        "note_moyenne": round(float(row.moyenne), 2) if row.moyenne else 0,
    }

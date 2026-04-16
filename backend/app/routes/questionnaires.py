"""Questionnaire routes."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.questionnaire import Questionnaire
from app.schemas.questionnaire import QuestionnaireCreate, QuestionnaireRead, QuestionnaireReponse

router = APIRouter(prefix="/api/questionnaires", tags=["questionnaires"])


@router.get("/", response_model=list[QuestionnaireRead])
async def list_questionnaires(
    patient_id: int | None = None,
    statut: str | None = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    query = select(Questionnaire).where(Questionnaire.medecin_id == medecin.id)
    if patient_id:
        query = query.where(Questionnaire.patient_id == patient_id)
    if statut:
        query = query.where(Questionnaire.statut == statut)
    query = query.order_by(Questionnaire.date_envoi.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=QuestionnaireRead, status_code=201)
async def create_questionnaire(
    data: QuestionnaireCreate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    q = Questionnaire(medecin_id=medecin.id, **data.model_dump())
    db.add(q)
    await db.commit()
    await db.refresh(q)
    return q


@router.get("/{questionnaire_id}", response_model=QuestionnaireRead)
async def get_questionnaire(
    questionnaire_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Questionnaire).where(
            Questionnaire.id == questionnaire_id, Questionnaire.medecin_id == medecin.id
        )
    )
    q = result.scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=404, detail="Questionnaire non trouve")
    return q


@router.post("/{questionnaire_id}/reponses", response_model=QuestionnaireRead)
async def submit_reponses(
    questionnaire_id: int,
    data: QuestionnaireReponse,
    db: AsyncSession = Depends(get_db),
):
    """Patient submits answers (no auth required for now - will use patient token later)."""
    result = await db.execute(
        select(Questionnaire).where(Questionnaire.id == questionnaire_id)
    )
    q = result.scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=404, detail="Questionnaire non trouve")
    if q.statut == "rempli":
        raise HTTPException(status_code=400, detail="Questionnaire deja rempli")

    q.reponses = data.reponses
    q.statut = "rempli"
    q.date_reponse = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(q)
    return q

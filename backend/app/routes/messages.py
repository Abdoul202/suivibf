"""Message routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.auth.security import get_current_medecin
from app.models.medecin import Medecin
from app.models.message import Message
from app.models.liaison import LiaisonMedecinPatient
from app.schemas.message import MessageCreate, MessageRead

router = APIRouter(prefix="/api/messages", tags=["messages"])


@router.get("/liaison/{liaison_id}", response_model=list[MessageRead])
async def list_messages(
    liaison_id: int,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    # Verify the doctor owns this liaison
    liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.id == liaison_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
        )
    )
    if not liaison.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Liaison non trouvee")

    query = (
        select(Message)
        .where(Message.liaison_id == liaison_id)
        .order_by(Message.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=MessageRead, status_code=201)
async def send_message(
    data: MessageCreate,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    # Verify ownership
    liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.id == data.liaison_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
        )
    )
    if not liaison.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Liaison non trouvee")

    msg = Message(
        liaison_id=data.liaison_id,
        auteur_type="medecin",
        auteur_id=medecin.id,
        contenu=data.contenu,
        photo_url=data.photo_url,
    )
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    return msg


@router.patch("/{message_id}/read")
async def mark_read(
    message_id: int,
    medecin: Medecin = Depends(get_current_medecin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Message).where(Message.id == message_id))
    msg = result.scalar_one_or_none()
    if not msg:
        raise HTTPException(status_code=404, detail="Message non trouve")

    # Verify the doctor owns the liaison
    liaison = await db.execute(
        select(LiaisonMedecinPatient).where(
            LiaisonMedecinPatient.id == msg.liaison_id,
            LiaisonMedecinPatient.medecin_id == medecin.id,
        )
    )
    if not liaison.scalar_one_or_none():
        raise HTTPException(status_code=403, detail="Acces interdit")

    msg.lu = True
    await db.commit()
    return {"status": "ok"}

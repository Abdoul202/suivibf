"""Message model for secure doctor-patient communication."""

from datetime import datetime

from sqlalchemy import Integer, String, Text, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    liaison_id: Mapped[int] = mapped_column(Integer, ForeignKey("liaisons.id"))
    auteur_type: Mapped[str] = mapped_column(String(10))  # patient, medecin
    auteur_id: Mapped[int] = mapped_column(Integer)
    contenu: Mapped[str] = mapped_column(Text)
    photo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    lu: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

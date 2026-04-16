"""Campagne (reminder campaign) model."""

from datetime import datetime

from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Campagne(Base):
    __tablename__ = "campagnes"

    id: Mapped[int] = mapped_column(primary_key=True)
    admin_id: Mapped[int] = mapped_column(Integer, ForeignKey("medecins.id"))
    titre: Mapped[str] = mapped_column(String(200))
    message: Mapped[str] = mapped_column(Text)
    cible_criteres: Mapped[dict] = mapped_column(JSON, default=dict)
    # {"age_min": 0, "age_max": 5, "sexe": "F", "derniere_visite_avant": "2026-01-01"}
    canal: Mapped[str] = mapped_column(String(20), default="push_sms")  # push, sms, push_sms
    date_envoi: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    statut: Mapped[str] = mapped_column(String(20), default="brouillon")
    # brouillon, planifie, envoye
    nb_envoyes: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

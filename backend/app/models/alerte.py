"""Alerte (complication alert) model."""

from datetime import datetime

from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Alerte(Base):
    __tablename__ = "alertes"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id"))
    medecin_id: Mapped[int] = mapped_column(Integer, ForeignKey("medecins.id"))
    niveau: Mapped[str] = mapped_column(String(20))  # info, urgent, critique
    contenu: Mapped[str] = mapped_column(Text)
    photo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    statut: Mapped[str] = mapped_column(String(20), default="en_attente")
    # statuts: en_attente, vue, en_cours, traitee
    date_traitement: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    patient: Mapped["Patient"] = relationship()  # noqa: F821
    medecin: Mapped["Medecin"] = relationship()  # noqa: F821

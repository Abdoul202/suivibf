"""Questionnaire model."""

from datetime import datetime

from sqlalchemy import Integer, String, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Questionnaire(Base):
    __tablename__ = "questionnaires"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id"))
    medecin_id: Mapped[int] = mapped_column(Integer, ForeignKey("medecins.id"))
    modele_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("modeles_suivi.id"), nullable=True
    )
    titre: Mapped[str] = mapped_column(String(200))
    questions: Mapped[list] = mapped_column(JSON)
    # [{"id": 1, "texte": "...", "type": "oui_non"/"echelle"/"texte"/"choix", "options": [...]}]
    reponses: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # {"1": true, "2": 7, "3": "texte libre"}
    statut: Mapped[str] = mapped_column(String(20), default="en_attente")
    # en_attente, rempli
    date_envoi: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    date_reponse: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

"""ModeleSuivi - reusable follow-up templates."""

from datetime import datetime

from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ModeleSuivi(Base):
    __tablename__ = "modeles_suivi"

    id: Mapped[int] = mapped_column(primary_key=True)
    medecin_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("medecins.id"), nullable=True
    )  # None = modele systeme
    nom: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    rdv_planning: Mapped[list] = mapped_column(JSON, default=list)
    # [{"jour": 7, "motif": "Controle J+7"}, {"jour": 30, "motif": "Controle J+30"}]
    questionnaires: Mapped[list] = mapped_column(JSON, default=list)
    # [{"jour": 7, "titre": "...", "questions": [...]}]
    rappels_medicaments: Mapped[list] = mapped_column(JSON, default=list)
    # [{"nom": "Paracetamol", "frequence": "3x/j", "heures": ["08:00","14:00","20:00"], "duree_jours": 7}]
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

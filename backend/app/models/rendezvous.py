"""RendezVous (appointment) model."""

from datetime import datetime

from sqlalchemy import Integer, String, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RendezVous(Base):
    __tablename__ = "rendezvous"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id"))
    medecin_id: Mapped[int] = mapped_column(Integer, ForeignKey("medecins.id"))
    date_heure: Mapped[datetime] = mapped_column(DateTime)
    motif: Mapped[str] = mapped_column(String(300), default="")
    statut: Mapped[str] = mapped_column(String(20), default="a_venir")
    # statuts: a_venir, confirme, effectue, rate, annule, reporte
    rappel_j2_envoye: Mapped[bool] = mapped_column(Boolean, default=False)
    rappel_j1_envoye: Mapped[bool] = mapped_column(Boolean, default=False)
    rappel_j0_envoye: Mapped[bool] = mapped_column(Boolean, default=False)
    modele_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("modeles_suivi.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    patient: Mapped["Patient"] = relationship()  # noqa: F821
    medecin: Mapped["Medecin"] = relationship()  # noqa: F821

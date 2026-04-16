"""Liaison medecin-patient model."""

from datetime import datetime

from sqlalchemy import Integer, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class LiaisonMedecinPatient(Base):
    __tablename__ = "liaisons"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id"))
    medecin_id: Mapped[int] = mapped_column(Integer, ForeignKey("medecins.id"))
    actif: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    patient: Mapped["Patient"] = relationship(back_populates="liaisons")  # noqa: F821
    medecin: Mapped["Medecin"] = relationship(back_populates="liaisons")  # noqa: F821

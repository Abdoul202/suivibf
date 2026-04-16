"""RappelMedicament model."""

from datetime import date, datetime

from sqlalchemy import Integer, String, Date, DateTime, Boolean, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class RappelMedicament(Base):
    __tablename__ = "rappels_medicaments"

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id"))
    medecin_id: Mapped[int] = mapped_column(Integer, ForeignKey("medecins.id"))
    nom_medicament: Mapped[str] = mapped_column(String(200))
    frequence: Mapped[str] = mapped_column(String(50))  # 1x/j, 2x/j, 3x/j
    heures: Mapped[list] = mapped_column(JSON, default=list)  # ["08:00", "20:00"]
    date_debut: Mapped[date] = mapped_column(Date)
    date_fin: Mapped[date] = mapped_column(Date)
    actif: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

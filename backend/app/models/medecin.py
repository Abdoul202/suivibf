"""Medecin (doctor) model."""

from datetime import datetime

from sqlalchemy import String, Integer, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Medecin(Base):
    __tablename__ = "medecins"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    specialite: Mapped[str] = mapped_column(String(100), default="Generaliste")
    service: Mapped[str] = mapped_column(String(100), default="")
    email: Mapped[str] = mapped_column(String(200), unique=True)
    telephone: Mapped[str] = mapped_column(String(20), default="")
    password_hash: Mapped[str] = mapped_column(String(200))
    etablissement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("etablissements.id"), nullable=True
    )
    actif: Mapped[bool] = mapped_column(Boolean, default=True)
    role: Mapped[str] = mapped_column(String(20), default="medecin")  # medecin, admin
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    etablissement: Mapped["Etablissement | None"] = relationship(back_populates="medecins")  # noqa: F821
    liaisons: Mapped[list["LiaisonMedecinPatient"]] = relationship(back_populates="medecin")  # noqa: F821

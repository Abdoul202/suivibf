"""Patient model."""

from datetime import datetime

from sqlalchemy import String, DateTime, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    telephone: Mapped[str] = mapped_column(String(20), unique=True)
    langue: Mapped[str] = mapped_column(String(10), default="fr")  # fr, moore
    fcm_token: Mapped[str | None] = mapped_column(String(300), nullable=True)
    actif: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    liaisons: Mapped[list["LiaisonMedecinPatient"]] = relationship(back_populates="patient")  # noqa: F821

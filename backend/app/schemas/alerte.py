"""Alerte schemas."""

from datetime import datetime

from pydantic import BaseModel


class AlerteCreate(BaseModel):
    medecin_id: int
    niveau: str = "info"  # info, urgent, critique
    contenu: str
    photo_url: str | None = None


class AlerteRead(BaseModel):
    id: int
    patient_id: int
    medecin_id: int
    niveau: str
    contenu: str
    photo_url: str | None
    statut: str
    date_traitement: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AlerteUpdate(BaseModel):
    statut: str | None = None  # vue, en_cours, traitee

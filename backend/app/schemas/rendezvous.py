"""RendezVous schemas."""

from datetime import datetime

from pydantic import BaseModel


class RendezVousCreate(BaseModel):
    patient_id: int
    date_heure: datetime
    motif: str = ""
    modele_id: int | None = None


class RendezVousRead(BaseModel):
    id: int
    patient_id: int
    medecin_id: int
    date_heure: datetime
    motif: str
    statut: str
    rappel_j2_envoye: bool
    rappel_j1_envoye: bool
    rappel_j0_envoye: bool
    modele_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class RendezVousUpdate(BaseModel):
    date_heure: datetime | None = None
    motif: str | None = None
    statut: str | None = None

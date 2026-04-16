"""RappelMedicament schemas."""

from datetime import date, datetime

from pydantic import BaseModel


class RappelCreate(BaseModel):
    patient_id: int
    nom_medicament: str
    frequence: str  # 1x/j, 2x/j, 3x/j
    heures: list[str]  # ["08:00", "20:00"]
    date_debut: date
    date_fin: date


class RappelRead(BaseModel):
    id: int
    patient_id: int
    medecin_id: int
    nom_medicament: str
    frequence: str
    heures: list[str]
    date_debut: date
    date_fin: date
    actif: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class RappelUpdate(BaseModel):
    frequence: str | None = None
    heures: list[str] | None = None
    date_fin: date | None = None
    actif: bool | None = None

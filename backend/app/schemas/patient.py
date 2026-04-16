"""Patient schemas."""

from datetime import datetime

from pydantic import BaseModel


class PatientCreate(BaseModel):
    nom: str
    prenom: str
    telephone: str
    langue: str = "fr"


class PatientRead(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    langue: str
    actif: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class PatientUpdate(BaseModel):
    nom: str | None = None
    prenom: str | None = None
    langue: str | None = None
    fcm_token: str | None = None

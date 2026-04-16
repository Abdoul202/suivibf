"""Medecin schemas."""

from datetime import datetime

from pydantic import BaseModel


class MedecinRead(BaseModel):
    id: int
    nom: str
    prenom: str
    specialite: str
    service: str
    email: str
    telephone: str
    etablissement_id: int | None
    actif: bool
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MedecinUpdate(BaseModel):
    nom: str | None = None
    prenom: str | None = None
    specialite: str | None = None
    service: str | None = None
    telephone: str | None = None
    etablissement_id: int | None = None

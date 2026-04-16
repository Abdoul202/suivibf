"""Etablissement schemas."""

from datetime import datetime

from pydantic import BaseModel


class EtablissementCreate(BaseModel):
    nom: str
    type: str  # hopital, clinique, csps
    adresse: str = ""
    telephone: str = ""
    latitude: float | None = None
    longitude: float | None = None


class EtablissementRead(BaseModel):
    id: int
    nom: str
    type: str
    adresse: str
    telephone: str
    latitude: float | None
    longitude: float | None
    created_at: datetime

    model_config = {"from_attributes": True}


class EtablissementUpdate(BaseModel):
    nom: str | None = None
    type: str | None = None
    adresse: str | None = None
    telephone: str | None = None
    latitude: float | None = None
    longitude: float | None = None

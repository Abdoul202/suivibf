"""Campagne schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class CampagneCreate(BaseModel):
    titre: str
    message: str
    cible_criteres: dict[str, Any] = {}
    canal: str = "push_sms"  # push, sms, push_sms
    date_envoi: datetime | None = None


class CampagneRead(BaseModel):
    id: int
    admin_id: int
    titre: str
    message: str
    cible_criteres: dict[str, Any]
    canal: str
    date_envoi: datetime | None
    statut: str
    nb_envoyes: int
    created_at: datetime

    model_config = {"from_attributes": True}


class CampagneUpdate(BaseModel):
    titre: str | None = None
    message: str | None = None
    cible_criteres: dict[str, Any] | None = None
    canal: str | None = None
    date_envoi: datetime | None = None
    statut: str | None = None

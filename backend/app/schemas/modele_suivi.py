"""ModeleSuivi schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ModeleSuiviCreate(BaseModel):
    nom: str
    description: str = ""
    rdv_planning: list[dict[str, Any]] = []
    questionnaires: list[dict[str, Any]] = []
    rappels_medicaments: list[dict[str, Any]] = []


class ModeleSuiviRead(BaseModel):
    id: int
    medecin_id: int | None
    nom: str
    description: str
    rdv_planning: list[dict[str, Any]]
    questionnaires: list[dict[str, Any]]
    rappels_medicaments: list[dict[str, Any]]
    created_at: datetime

    model_config = {"from_attributes": True}

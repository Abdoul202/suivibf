"""Questionnaire schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class QuestionnaireCreate(BaseModel):
    patient_id: int
    titre: str
    questions: list[dict[str, Any]]
    # [{"id": 1, "texte": "...", "type": "oui_non", "options": [...]}]
    modele_id: int | None = None


class QuestionnaireRead(BaseModel):
    id: int
    patient_id: int
    medecin_id: int
    modele_id: int | None
    titre: str
    questions: list[dict[str, Any]]
    reponses: dict[str, Any] | None
    statut: str
    date_envoi: datetime
    date_reponse: datetime | None

    model_config = {"from_attributes": True}


class QuestionnaireReponse(BaseModel):
    reponses: dict[str, Any]
    # {"1": true, "2": 7, "3": "texte libre"}

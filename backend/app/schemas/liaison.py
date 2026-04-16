"""Liaison schemas."""

from datetime import datetime

from pydantic import BaseModel


class LiaisonCreate(BaseModel):
    patient_id: int


class LiaisonRead(BaseModel):
    id: int
    patient_id: int
    medecin_id: int
    actif: bool
    created_at: datetime

    model_config = {"from_attributes": True}

"""Notation schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class NotationCreate(BaseModel):
    rdv_id: int
    note: int = Field(ge=1, le=5)
    commentaire: str = ""


class NotationRead(BaseModel):
    id: int
    rdv_id: int
    note: int
    commentaire: str
    created_at: datetime

    model_config = {"from_attributes": True}

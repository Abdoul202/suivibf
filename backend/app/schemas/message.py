"""Message schemas."""

from datetime import datetime

from pydantic import BaseModel


class MessageCreate(BaseModel):
    liaison_id: int
    contenu: str
    photo_url: str | None = None


class MessageRead(BaseModel):
    id: int
    liaison_id: int
    auteur_type: str
    auteur_id: int
    contenu: str
    photo_url: str | None
    lu: bool
    created_at: datetime

    model_config = {"from_attributes": True}

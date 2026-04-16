"""Notation (anonymous rating) model."""

from datetime import datetime

from sqlalchemy import Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Notation(Base):
    __tablename__ = "notations"

    id: Mapped[int] = mapped_column(primary_key=True)
    rdv_id: Mapped[int] = mapped_column(Integer, ForeignKey("rendezvous.id"))
    note: Mapped[int] = mapped_column(Integer)  # 1-5
    commentaire: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

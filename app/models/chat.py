from __future__ import annotations

from typing import List

from sqlalchemy import JSON
try:
    from sqlalchemy.dialects.postgresql import JSONB
except ImportError:  # pragma: no cover - fallback for non-Postgres envs
    JSONB = None
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin
from app.types.chat import ChatMessage


JSONType = JSONB if JSONB is not None else JSON


class Chat(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "chats"

    messages: Mapped[List[ChatMessage]] = mapped_column(JSONType, default=list, nullable=False)

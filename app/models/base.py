from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import func, DateTime
import uuid
from datetime import datetime
try:
    from sqlalchemy.dialects.postgresql import UUID as PGUUID
except ImportError:  # pragma: no cover
    from sqlalchemy import Uuid as PGUUID  # type: ignore[assignment]


class Base(DeclarativeBase):
    pass


def default_uuid() -> uuid.UUID:
    return uuid.uuid4()


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class UUIDMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=default_uuid, unique=True
    )

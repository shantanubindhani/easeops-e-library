from sqlmodel import SQLModel
from pydantic import BaseModel
from datetime import datetime, timezone as tz
from sqlmodel import Field
from uuid import UUID, uuid4


class Base(BaseModel):
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        index=True,
        nullable=False,
    )
    created_at: datetime | None = Field(default_factory=lambda: datetime.now(tz.utc))
    updated_at: datetime | None = Field(
        sa_column_kwargs={"onupdate": lambda: datetime.now(tz.utc)},
        default_factory=lambda: datetime.now(tz.utc),
    )

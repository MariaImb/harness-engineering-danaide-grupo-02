"""Pydantic schemas for ticket HTTP payloads."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator

ALLOWED_PRIORITIES = frozenset({"baja", "media", "alta", "urgente"})

TrimmedClient = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=120),
]
TrimmedCategory = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=80),
]
TrimmedDescription = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=2000),
]
TrimmedPriority = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
]


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    client: TrimmedClient
    category: TrimmedCategory
    priority: TrimmedPriority
    description: TrimmedDescription

    @field_validator("priority")
    @classmethod
    def priority_must_be_exact(cls, value: str) -> str:
        if value not in ALLOWED_PRIORITIES:
            raise ValueError("priority must be baja, media, alta or urgente")
        return value


class TicketRead(BaseModel):
    id: str
    client: str
    category: str
    priority: str
    description: str
    first_response_due_at: datetime
    resolution_due_at: datetime

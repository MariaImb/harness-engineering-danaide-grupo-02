"""Pydantic schemas for ticket HTTP payloads."""

from pydantic import BaseModel, ConfigDict


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    client: str
    category: str
    priority: str
    description: str


class TicketRead(BaseModel):
    id: str
    client: str
    category: str
    priority: str
    description: str

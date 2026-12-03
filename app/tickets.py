"""Ticket routes: create, get by id, list."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import require_agent
from app.db import get_db
from app.models import Ticket
from app.schemas import TicketCreate, TicketRead

router = APIRouter(
    prefix="/tickets",
    tags=["tickets"],
    dependencies=[Depends(require_agent)],
)


def _to_read(ticket: Ticket) -> TicketRead:
    return TicketRead(
        id=str(ticket.id),
        client=ticket.client,
        category=ticket.category,
        priority=ticket.priority,
        description=ticket.description,
    )


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(
    payload: TicketCreate,
    db: Annotated[Session, Depends(get_db)],
) -> TicketRead:
    ticket = Ticket(
        id=uuid.uuid4(),
        client=payload.client,
        category=payload.category,
        priority=payload.priority,
        description=payload.description,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return _to_read(ticket)


@router.get("", response_model=list[TicketRead])
def list_tickets() -> list[TicketRead]:
    # Stub for T5 role gate; full ordering lands in T9.
    return []


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: str) -> TicketRead:
    # Stub for T5 role gate; full lookup lands in T8.
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")

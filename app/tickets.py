"""Ticket routes: create, get by id, list."""

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_agent
from app.clock import get_now
from app.db import get_db
from app.models import Ticket
from app.schemas import TicketCreate, TicketRead
from app.sla import BUSINESS_TZ, due_dates

TICKET_NOT_FOUND_MESSAGE = "No encontramos ese ticket."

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
        first_response_due_at=ticket.first_response_due_at.astimezone(BUSINESS_TZ),
        resolution_due_at=ticket.resolution_due_at.astimezone(BUSINESS_TZ),
    )


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(
    payload: TicketCreate,
    db: Annotated[Session, Depends(get_db)],
    now: Annotated[datetime, Depends(get_now)],
) -> TicketRead:
    first_response_due_at, resolution_due_at = due_dates(now, payload.priority)
    ticket = Ticket(
        id=uuid.uuid4(),
        created_at=now,
        first_response_due_at=first_response_due_at,
        resolution_due_at=resolution_due_at,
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
def list_tickets(
    db: Annotated[Session, Depends(get_db)],
) -> list[TicketRead]:
    tickets = db.scalars(
        select(Ticket).order_by(Ticket.created_at.desc())
    ).all()
    return [_to_read(ticket) for ticket in tickets]


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(
    ticket_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> TicketRead:
    try:
        parsed_id = uuid.UUID(ticket_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "cause": "ticket_not_found",
                "message": TICKET_NOT_FOUND_MESSAGE,
            },
        ) from None

    ticket = db.scalar(select(Ticket).where(Ticket.id == parsed_id))
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "cause": "ticket_not_found",
                "message": TICKET_NOT_FOUND_MESSAGE,
            },
        )
    return _to_read(ticket)

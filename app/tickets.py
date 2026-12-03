"""Ticket routes: create, get by id, list."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_db
from app.models import Ticket, User
from app.schemas import TicketCreate, TicketRead

router = APIRouter(prefix="/tickets", tags=["tickets"])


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
    _user: Annotated[User, Depends(get_current_user)],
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

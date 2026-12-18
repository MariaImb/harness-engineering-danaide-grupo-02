"""Spec 002 — T2: reloj inyectable (habilita R3, R4 y R5 con instantes fijos)."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import select

from app.clock import get_now
from app.main import app
from app.models import Ticket

FIXED_NOW = datetime(2027, 1, 4, 13, 0, 0, 123456, tzinfo=UTC)

PAYLOAD = {
    "client": "Acme Sintética",
    "category": "Accesos",
    "priority": "urgente",
    "description": "No puede ingresar",
}


def test_clock_returns_aware_utc_now() -> None:
    now = get_now()
    assert now.tzinfo is not None
    assert now.utcoffset().total_seconds() == 0


def test_clock_override_sets_ticket_creation_instant(client, db_session) -> None:
    app.dependency_overrides[get_now] = lambda: FIXED_NOW
    try:
        response = client.post("/tickets", headers={"X-User-Id": "agent-1"}, json=PAYLOAD)
    finally:
        app.dependency_overrides.pop(get_now, None)

    assert response.status_code == 201
    ticket = db_session.scalar(select(Ticket).where(Ticket.id == uuid.UUID(response.json()["id"])))
    assert ticket.created_at == FIXED_NOW

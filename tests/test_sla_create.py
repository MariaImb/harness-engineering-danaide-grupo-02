"""Spec 002 — R3, R4, R7, R8, R9: crear calcula y devuelve los vencimientos (T4, T6)."""

import re
from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.clock import get_now
from app.main import app
from app.models import Ticket
from app.sla import BUSINESS_TZ

AGENT = {"X-User-Id": "agent-1"}
ISO_WITH_SECONDS_BA = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}-03:00$")
INVALID_DATA_MESSAGE = "Revisá los datos del ticket: hay información faltante o incorrecta."


def payload(priority: str) -> dict[str, str]:
    return {
        "client": "Acme Sintética",
        "category": "Accesos",
        "priority": priority,
        "description": "No puede ingresar",
    }


def create_at(client, created: datetime, priority: str):
    app.dependency_overrides[get_now] = lambda: created
    try:
        return client.post("/tickets", headers=AGENT, json=payload(priority))
    finally:
        app.dependency_overrides.pop(get_now, None)


def count_tickets(db_session) -> int:
    return db_session.scalar(select(func.count()).select_from(Ticket)) or 0


# Filas de «Ejemplos» del spec 002: (creación, prioridad, primera respuesta, resolución).
EXAMPLES = [
    ("2027-01-04T10:00:00", "urgente", "2027-01-04T11:00:00-03:00", "2027-01-04T14:00:00-03:00"),
    ("2027-01-04T17:30:00", "urgente", "2027-01-05T09:30:00-03:00", "2027-01-05T12:30:00-03:00"),
    ("2027-01-04T18:00:00", "urgente", "2027-01-05T10:00:00-03:00", "2027-01-05T13:00:00-03:00"),
    ("2027-01-08T17:00:00", "alta", "2027-01-11T12:00:00-03:00", "2027-01-13T14:00:00-03:00"),
    ("2027-01-09T11:00:00", "media", "2027-01-11T17:00:00-03:00", "2027-01-20T18:00:00-03:00"),
    ("2027-01-04T08:00:00", "baja", "2027-01-06T15:00:00-03:00", "2027-01-21T12:00:00-03:00"),
]


@pytest.mark.parametrize(("created", "priority", "first_response", "_resolution"), EXAMPLES)
def test_r3_create_computes_first_response_due(
    client, created, priority, first_response, _resolution
) -> None:
    created_at = datetime.fromisoformat(created).replace(tzinfo=BUSINESS_TZ)
    response = create_at(client, created_at, priority)
    assert response.status_code == 201
    assert response.json()["first_response_due_at"] == first_response


@pytest.mark.parametrize(("created", "priority", "_first_response", "resolution"), EXAMPLES)
def test_r4_create_computes_resolution_due(
    client, created, priority, _first_response, resolution
) -> None:
    created_at = datetime.fromisoformat(created).replace(tzinfo=BUSINESS_TZ)
    response = create_at(client, created_at, priority)
    assert response.status_code == 201
    assert response.json()["resolution_due_at"] == resolution


def test_r7_create_returns_ticket_fields_plus_due_dates(client) -> None:
    response = create_at(client, datetime(2027, 1, 4, 10, tzinfo=BUSINESS_TZ), "urgente")
    assert response.status_code == 201
    assert set(response.json()) == {
        "id",
        "client",
        "category",
        "priority",
        "description",
        "first_response_due_at",
        "resolution_due_at",
    }


def test_r8_due_dates_have_seconds_and_buenos_aires_offset(client) -> None:
    created_at = datetime(2027, 1, 4, 10, 15, 42, 987654, tzinfo=BUSINESS_TZ)
    body = create_at(client, created_at, "alta").json()
    assert ISO_WITH_SECONDS_BA.match(body["first_response_due_at"])
    assert ISO_WITH_SECONDS_BA.match(body["resolution_due_at"])
    assert body["first_response_due_at"] == "2027-01-04T14:15:42-03:00"


@pytest.mark.parametrize("field", ["first_response_due_at", "resolution_due_at"])
def test_r9_create_rejects_due_dates_in_payload(client, db_session, field) -> None:
    before = count_tickets(db_session)
    body = payload("media") | {field: "2027-01-04T11:00:00-03:00"}

    response = client.post("/tickets", headers=AGENT, json=body)

    assert response.status_code == 422
    assert response.json() == {
        "detail": {"cause": "invalid_data", "message": INVALID_DATA_MESSAGE}
    }
    assert count_tickets(db_session) == before

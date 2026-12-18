"""Spec 002 — R7, R10: consultar y listar devuelven los vencimientos guardados (T5)."""

from datetime import datetime

from app.clock import get_now
from app.main import app
from app.sla import BUSINESS_TZ

AGENT = {"X-User-Id": "agent-1"}
PAYLOAD = {
    "client": "Acme Sintética",
    "category": "Accesos",
    "priority": "urgente",
    "description": "No puede ingresar",
}


def set_clock(moment: datetime) -> None:
    app.dependency_overrides[get_now] = lambda: moment


def test_r7_get_and_list_include_due_dates(client) -> None:
    set_clock(datetime(2027, 1, 4, 10, tzinfo=BUSINESS_TZ))
    try:
        ticket_id = client.post("/tickets", headers=AGENT, json=PAYLOAD).json()["id"]
    finally:
        app.dependency_overrides.pop(get_now, None)

    fetched = client.get(f"/tickets/{ticket_id}", headers=AGENT).json()
    assert fetched["first_response_due_at"] == "2027-01-04T11:00:00-03:00"
    assert fetched["resolution_due_at"] == "2027-01-04T14:00:00-03:00"

    listed = client.get("/tickets", headers=AGENT).json()
    assert all({"first_response_due_at", "resolution_due_at"} <= set(item) for item in listed)
    match = next(item for item in listed if item["id"] == ticket_id)
    assert match["first_response_due_at"] == "2027-01-04T11:00:00-03:00"
    assert match["resolution_due_at"] == "2027-01-04T14:00:00-03:00"


def test_r10_due_dates_do_not_change_when_clock_moves(client) -> None:
    set_clock(datetime(2027, 1, 4, 10, tzinfo=BUSINESS_TZ))
    try:
        ticket_id = client.post("/tickets", headers=AGENT, json=PAYLOAD).json()["id"]
        first = client.get(f"/tickets/{ticket_id}", headers=AGENT).json()
        set_clock(datetime(2027, 3, 1, 15, tzinfo=BUSINESS_TZ))
        second = client.get(f"/tickets/{ticket_id}", headers=AGENT).json()
    finally:
        app.dependency_overrides.pop(get_now, None)

    assert first["first_response_due_at"] == second["first_response_due_at"]
    assert first["resolution_due_at"] == second["resolution_due_at"]

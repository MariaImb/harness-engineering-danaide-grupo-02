"""R8, R11, R21, R22: crear ticket válido (T6)."""

import uuid

from sqlalchemy import func, select

from app.models import Ticket

VALID_PRIORITIES = ("baja", "media", "alta", "urgente")

VALID_PAYLOAD = {
    "client": "acme",
    "category": "acceso",
    "priority": "media",
    "description": "No puedo ingresar al portal",
}


def _count_tickets(db_session) -> int:
    return db_session.scalar(select(func.count()).select_from(Ticket)) or 0


def test_r8_create_ticket_returns_201_with_only_r21_fields(client, db_session) -> None:
    before = _count_tickets(db_session)

    response = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 201
    body = response.json()
    assert set(body.keys()) == {
        "id",
        "client",
        "category",
        "priority",
        "description",
        # Spec 002 R7 (MDA-4) amplía R21 con los dos vencimientos.
        "first_response_due_at",
        "resolution_due_at",
    }
    assert body["client"] == "acme"
    assert body["category"] == "acceso"
    assert body["priority"] == "media"
    assert body["description"] == "No puedo ingresar al portal"
    assert _count_tickets(db_session) == before + 1


def test_r21_ticket_id_is_uuid_v4_string(client) -> None:
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 201
    ticket_id = response.json()["id"]
    assert isinstance(ticket_id, str)
    parsed = uuid.UUID(ticket_id)
    assert parsed.version == 4


def test_r11_two_creates_with_same_data_get_distinct_ids(client) -> None:
    first = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=VALID_PAYLOAD,
    )
    second = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=VALID_PAYLOAD,
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]


def test_r8_all_exact_priorities_accepted(client, db_session) -> None:
    for priority in VALID_PRIORITIES:
        payload = {**VALID_PAYLOAD, "priority": priority}
        response = client.post(
            "/tickets",
            headers={"X-User-Id": "agent-1"},
            json=payload,
        )
        assert response.status_code == 201, priority
        assert response.json()["priority"] == priority

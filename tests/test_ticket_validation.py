"""R8–R10, R16, R18–R20: validación, trim y longitudes al crear (T7)."""

import pytest
from sqlalchemy import func, select

from app.models import Ticket

INVALID_DATA_MESSAGE = (
    "Revisá los datos del ticket: hay información faltante o incorrecta."
)

BASE_PAYLOAD = {
    "client": "acme",
    "category": "acceso",
    "priority": "media",
    "description": "No puedo ingresar al portal",
}


def _count_tickets(db_session) -> int:
    return db_session.scalar(select(func.count()).select_from(Ticket)) or 0


def _assert_invalid_data(response) -> None:
    assert response.status_code == 422
    assert response.json() == {
        "detail": {
            "cause": "invalid_data",
            "message": INVALID_DATA_MESSAGE,
        }
    }


@pytest.mark.parametrize("missing_field", ["client", "category", "priority", "description"])
def test_r9_missing_field_rejected(client, db_session, missing_field: str) -> None:
    payload = {k: v for k, v in BASE_PAYLOAD.items() if k != missing_field}
    before = _count_tickets(db_session)
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=payload,
    )
    _assert_invalid_data(response)
    assert _count_tickets(db_session) == before


@pytest.mark.parametrize("field", ["client", "category", "priority", "description"])
@pytest.mark.parametrize("value", ["", "   "])
def test_r9_empty_or_whitespace_field_rejected(
    client, db_session, field: str, value: str
) -> None:
    payload = {**BASE_PAYLOAD, field: value}
    before = _count_tickets(db_session)
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=payload,
    )
    _assert_invalid_data(response)
    assert _count_tickets(db_session) == before


@pytest.mark.parametrize(
    "priority",
    ["Media", "MEDIA", "critical", "low", "Baja", "URGENTE", "alta!"],
)
def test_r10_invalid_priority_variants_rejected(client, db_session, priority: str) -> None:
    payload = {**BASE_PAYLOAD, "priority": priority}
    before = _count_tickets(db_session)
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=payload,
    )
    _assert_invalid_data(response)
    assert _count_tickets(db_session) == before


@pytest.mark.parametrize(
    ("field", "limit"),
    [("client", 120), ("category", 80), ("description", 2000)],
)
def test_r16_field_over_max_length_rejected(
    client, db_session, field: str, limit: int
) -> None:
    payload = {**BASE_PAYLOAD, field: "x" * (limit + 1)}
    before = _count_tickets(db_session)
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=payload,
    )
    _assert_invalid_data(response)
    assert _count_tickets(db_session) == before


def test_r16_length_counted_after_trim(client, db_session) -> None:
    """R16: límites sobre el texto ya recortado (Unicode)."""
    # 120 chars + spaces laterales → tras trim queda en el límite → OK
    ok = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json={**BASE_PAYLOAD, "client": "  " + ("c" * 120) + "  "},
    )
    assert ok.status_code == 201
    assert len(ok.json()["client"]) == 120

    # 121 chars reales tras trim → inválido
    before = _count_tickets(db_session)
    bad = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json={**BASE_PAYLOAD, "client": "  " + ("c" * 121) + "  "},
    )
    _assert_invalid_data(bad)
    assert _count_tickets(db_session) == before


def test_r18_extra_field_rejected(client, db_session) -> None:
    payload = {**BASE_PAYLOAD, "extra": "nope"}
    before = _count_tickets(db_session)
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=payload,
    )
    _assert_invalid_data(response)
    assert _count_tickets(db_session) == before


def test_r20_trim_persisted_and_returned(client) -> None:
    payload = {
        "client": "  acme  ",
        "category": "  acceso  ",
        "priority": "  media  ",
        "description": "  hola  ",
    }
    created = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=payload,
    )
    assert created.status_code == 201
    body = created.json()
    assert body["client"] == "acme"
    assert body["category"] == "acceso"
    assert body["priority"] == "media"
    assert body["description"] == "hola"

    fetched = client.get(
        f"/tickets/{body['id']}",
        headers={"X-User-Id": "agent-1"},
    )
    assert fetched.status_code == 200
    assert fetched.json()["client"] == "acme"
    assert fetched.json()["priority"] == "media"

    listed = client.get("/tickets", headers={"X-User-Id": "agent-1"})
    assert listed.status_code == 200
    match = next(t for t in listed.json() if t["id"] == body["id"])
    assert match["client"] == "acme"
    assert match["category"] == "acceso"
    assert match["description"] == "hola"

"""R6, R7, R19, R22: rol operaciones rechazado antes de validar el body (T5)."""

from sqlalchemy import func, select

from app.models import Ticket

FORBIDDEN_ROLE_MESSAGE = "Tu usuario no puede crear ni consultar tickets."

INVALID_PAYLOAD = {
    "client": "",
    "category": "",
    "priority": "INVALIDA",
    "description": "",
}

VALID_PAYLOAD = {
    "client": "acme",
    "category": "acceso",
    "priority": "media",
    "description": "No puedo ingresar al portal",
}


def _is_forbidden_role(response) -> None:
    assert response.status_code == 403
    body = response.json()
    assert body == {
        "detail": {
            "cause": "forbidden_role",
            "message": FORBIDDEN_ROLE_MESSAGE,
        }
    }
    assert set(body["detail"].keys()) == {"cause", "message"}
    assert "id" not in body
    assert "client" not in body


def _count_tickets(db_session) -> int:
    return db_session.scalar(select(func.count()).select_from(Ticket)) or 0


def test_r6_ops_cannot_create_ticket(client, db_session) -> None:
    before = _count_tickets(db_session)
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "ops-1"},
        json=VALID_PAYLOAD,
    )
    _is_forbidden_role(response)
    assert _count_tickets(db_session) == before


def test_r6_ops_cannot_get_ticket(client) -> None:
    created = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=VALID_PAYLOAD,
    )
    assert created.status_code == 201
    ticket_id = created.json()["id"]

    response = client.get(
        f"/tickets/{ticket_id}",
        headers={"X-User-Id": "ops-1"},
    )
    _is_forbidden_role(response)


def test_r6_ops_cannot_list_tickets(client) -> None:
    response = client.get(
        "/tickets",
        headers={"X-User-Id": "ops-1"},
    )
    _is_forbidden_role(response)


def test_r7_ops_with_invalid_body_gets_forbidden_role_not_invalid_data(
    client, db_session
) -> None:
    before = _count_tickets(db_session)
    response = client.post(
        "/tickets",
        headers={"X-User-Id": "ops-1"},
        json=INVALID_PAYLOAD,
    )
    _is_forbidden_role(response)
    assert response.json()["detail"]["cause"] != "invalid_data"
    assert _count_tickets(db_session) == before

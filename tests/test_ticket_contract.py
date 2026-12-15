"""R19, R22: contrato HTTP de tickets (rutas, códigos y cuerpo de los rechazos)."""

import pytest

VALID_PAYLOAD = {
    "client": "acme",
    "category": "acceso",
    "priority": "media",
    "description": "No puedo ingresar al portal",
}

MISSING_ID = "00000000-0000-4000-8000-000000000099"

OPERATIONS = [
    ("POST", "/tickets", VALID_PAYLOAD),
    ("GET", f"/tickets/{MISSING_ID}", None),
    ("GET", "/tickets", None),
]

MISSING_CREDENTIALS = (
    401,
    "missing_credentials",
    "No pudimos identificarte. Volvé a iniciar sesión e intentá de nuevo.",
)
UNKNOWN_USER = (
    401,
    "unknown_user",
    "No reconocemos tu usuario. Pedile acceso a quien administra el sistema.",
)
FORBIDDEN_ROLE = (
    403,
    "forbidden_role",
    "Tu usuario no puede crear ni consultar tickets.",
)


def _assert_rejected(response, expected: tuple[int, str, str]) -> None:
    status_code, cause, message = expected
    assert response.status_code == status_code
    assert response.json() == {"detail": {"cause": cause, "message": message}}


@pytest.mark.parametrize(("method", "path", "payload"), OPERATIONS)
@pytest.mark.parametrize(
    ("headers", "expected"),
    [
        ({}, MISSING_CREDENTIALS),
        ({"X-User-Id": ""}, MISSING_CREDENTIALS),
        ({"X-User-Id": "unknown-99"}, UNKNOWN_USER),
        ({"X-User-Id": "ops-1"}, FORBIDDEN_ROLE),
    ],
)
def test_r19_every_operation_rejects_caller_with_cause_and_message(
    client, method, path, payload, headers, expected
) -> None:
    response = client.request(method, path, headers=headers, json=payload)
    _assert_rejected(response, expected)


def test_r19_invalid_data_has_cause_and_message(client) -> None:
    response = client.post("/tickets", headers={"X-User-Id": "agent-1"}, json={})
    _assert_rejected(
        response,
        (
            422,
            "invalid_data",
            "Revisá los datos del ticket: hay información faltante o incorrecta.",
        ),
    )


def test_r19_missing_ticket_has_cause_and_message(client) -> None:
    response = client.get(f"/tickets/{MISSING_ID}", headers={"X-User-Id": "agent-1"})
    _assert_rejected(response, (404, "ticket_not_found", "No encontramos ese ticket."))


def test_r22_agent_can_create_get_and_list(client) -> None:
    headers = {"X-User-Id": "agent-1"}

    created = client.post("/tickets", headers=headers, json=VALID_PAYLOAD)
    assert created.status_code == 201
    ticket = created.json()

    fetched = client.get(f"/tickets/{ticket['id']}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json() == ticket

    listed = client.get("/tickets", headers=headers)
    assert listed.status_code == 200
    assert ticket in listed.json()

"""R12, R13, R19, R21, R22: consultar ticket por id (T8)."""

TICKET_NOT_FOUND_MESSAGE = "No encontramos ese ticket."

VALID_PAYLOAD = {
    "client": "acme",
    "category": "acceso",
    "priority": "media",
    "description": "No puedo ingresar al portal",
}


def test_r12_get_existing_ticket_returns_200_with_only_r21_fields(client) -> None:
    created = client.post(
        "/tickets",
        headers={"X-User-Id": "agent-1"},
        json=VALID_PAYLOAD,
    )
    assert created.status_code == 201
    ticket_id = created.json()["id"]

    response = client.get(
        f"/tickets/{ticket_id}",
        headers={"X-User-Id": "agent-1"},
    )

    assert response.status_code == 200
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
    r21_fields = ("id", "client", "category", "priority", "description")
    assert {key: body[key] for key in r21_fields} == {
        "id": ticket_id,
        "client": "acme",
        "category": "acceso",
        "priority": "media",
        "description": "No puedo ingresar al portal",
    }
    assert body == created.json()


def test_r13_get_missing_ticket_returns_404_ticket_not_found(client) -> None:
    missing_id = "00000000-0000-4000-8000-000000000099"
    response = client.get(
        f"/tickets/{missing_id}",
        headers={"X-User-Id": "agent-1"},
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": {
            "cause": "ticket_not_found",
            "message": TICKET_NOT_FOUND_MESSAGE,
        }
    }

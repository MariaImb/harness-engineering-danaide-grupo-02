"""R14, R15, R17, R21, R22: listado de tickets (T9)."""

from sqlalchemy import text

VALID_PAYLOAD = {
    "client": "acme",
    "category": "acceso",
    "priority": "media",
    "description": "No puedo ingresar al portal",
}


def _create_tickets(client, count: int) -> list[str]:
    """Crea `count` tickets y devuelve sus ids en orden de creación."""
    ids: list[str] = []
    for i in range(count):
        created = client.post(
            "/tickets",
            headers={"X-User-Id": "agent-1"},
            json={**VALID_PAYLOAD, "client": f"client-{i}"},
        )
        assert created.status_code == 201
        ids.append(created.json()["id"])
    return ids


def test_r15_list_empty_returns_200_and_empty_array(client, engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE tickets"))

    response = client.get("/tickets", headers={"X-User-Id": "agent-1"})

    assert response.status_code == 200
    assert response.json() == []


def test_r14_list_returns_all_tickets_with_only_r21_fields(
    client, engine
) -> None:
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE tickets"))

    ids = _create_tickets(client, 3)

    response = client.get("/tickets", headers={"X-User-Id": "agent-1"})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 3
    for item in body:
        assert set(item.keys()) == {
            "id",
            "client",
            "category",
            "priority",
            "description",
            # Spec 002 R7 (MDA-4) amplía R21 con los dos vencimientos.
            "first_response_due_at",
            "resolution_due_at",
        }
    assert {item["id"] for item in body} == set(ids)


def test_r17_list_is_ordered_newest_first(client, engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE tickets"))

    ids = _create_tickets(client, 3)

    response = client.get("/tickets", headers={"X-User-Id": "agent-1"})

    assert response.status_code == 200
    # Más reciente primero: el último creado es ids[-1]
    assert [item["id"] for item in response.json()] == list(reversed(ids))

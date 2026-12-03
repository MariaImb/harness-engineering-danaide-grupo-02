"""R14, R15, R17, R21, R22: listado de tickets (T9)."""

from sqlalchemy import text


VALID_PAYLOAD = {
    "client": "acme",
    "category": "acceso",
    "priority": "media",
    "description": "No puedo ingresar al portal",
}


def test_list_empty_returns_200_and_empty_array(client, engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE tickets"))

    response = client.get("/tickets", headers={"X-User-Id": "agent-1"})

    assert response.status_code == 200
    assert response.json() == []


def test_list_returns_all_tickets_newest_first_with_only_r21_fields(
    client, engine
) -> None:
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE tickets"))

    ids: list[str] = []
    for i in range(3):
        payload = {**VALID_PAYLOAD, "client": f"client-{i}"}
        created = client.post(
            "/tickets",
            headers={"X-User-Id": "agent-1"},
            json=payload,
        )
        assert created.status_code == 201
        ids.append(created.json()["id"])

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
        }
    # Más reciente primero: el último creado es ids[-1]
    assert [item["id"] for item in body] == list(reversed(ids))

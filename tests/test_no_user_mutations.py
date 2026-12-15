"""R2: no hay alta ni cambio de usuarios; POST/PATCH /users → 404 sin R19."""

from sqlalchemy import select

from app.models import User


def _is_r19_error_body(body: object) -> bool:
    """True si el JSON sigue el formato R19: detail.cause + detail.message."""
    if not isinstance(body, dict):
        return False
    detail = body.get("detail")
    return (
        isinstance(detail, dict)
        and "cause" in detail
        and "message" in detail
    )


def _seeded_users(db_session) -> dict[str, str]:
    users = db_session.scalars(select(User).order_by(User.id)).all()
    return {user.id: user.role for user in users}


def test_r2_post_users_returns_404_without_r19_and_seed_unchanged(
    client, db_session
) -> None:
    before = _seeded_users(db_session)

    response = client.post(
        "/users",
        json={"id": "new-1", "role": "agente"},
    )

    assert response.status_code == 404
    assert not _is_r19_error_body(response.json())
    assert _seeded_users(db_session) == before == {
        "agent-1": "agente",
        "ops-1": "operaciones",
    }


def test_r2_patch_users_returns_404_without_r19_and_seed_unchanged(
    client, db_session
) -> None:
    before = _seeded_users(db_session)

    response = client.patch(
        "/users/agent-1",
        json={"role": "operaciones"},
    )

    assert response.status_code == 404
    assert not _is_r19_error_body(response.json())
    assert _seeded_users(db_session) == before == {
        "agent-1": "agente",
        "ops-1": "operaciones",
    }

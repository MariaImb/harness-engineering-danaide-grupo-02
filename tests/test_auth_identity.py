"""R3, R4, R5, R19: identidad por X-User-Id vía dependencia FastAPI."""

import pytest
from fastapi import HTTPException

from app.auth import get_current_user

MISSING_CREDENTIALS_MESSAGE = (
    "No pudimos identificarte. Volvé a iniciar sesión e intentá de nuevo."
)
UNKNOWN_USER_MESSAGE = (
    "No reconocemos tu usuario. Pedile acceso a quien administra el sistema."
)


def test_r3_resolves_agent_1_as_agente(db_session) -> None:
    user = get_current_user(x_user_id="agent-1", db=db_session)

    assert user.id == "agent-1"
    assert user.role == "agente"


def test_r3_resolves_ops_1_as_operaciones(db_session) -> None:
    user = get_current_user(x_user_id="ops-1", db=db_session)

    assert user.id == "ops-1"
    assert user.role == "operaciones"


@pytest.mark.parametrize("x_user_id", [None, ""])
def test_r4_missing_or_empty_header_raises_missing_credentials(
    db_session, x_user_id: str | None
) -> None:
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(x_user_id=x_user_id, db=db_session)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == {
        "cause": "missing_credentials",
        "message": MISSING_CREDENTIALS_MESSAGE,
    }
    assert "ticket" not in str(exc_info.value.detail).lower()


def test_r5_unknown_user_raises_unknown_user(db_session) -> None:
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(x_user_id="unknown-99", db=db_session)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == {
        "cause": "unknown_user",
        "message": UNKNOWN_USER_MESSAGE,
    }
    assert "ticket" not in str(exc_info.value.detail).lower()

"""R1: usuarios sintéticos precargados en la DB de prueba."""

from sqlalchemy import select

from app.models import User


def test_r1_exactly_two_seeded_users(db_session) -> None:
    users = db_session.scalars(select(User).order_by(User.id)).all()

    assert len(users) == 2
    by_id = {user.id: user.role for user in users}
    assert by_id == {
        "agent-1": "agente",
        "ops-1": "operaciones",
    }
    assert all(isinstance(user.role, str) and user.role for user in users)

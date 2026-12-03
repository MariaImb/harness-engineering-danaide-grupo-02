"""Create users table and seed synthetic users.

Revision ID: 001
Revises:
Create Date: 2026-12-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

users_table = sa.table(
    "users",
    sa.column("id", sa.String),
    sa.column("role", sa.String),
)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=64), primary_key=True, nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
    )
    op.bulk_insert(
        users_table,
        [
            {"id": "agent-1", "role": "agente"},
            {"id": "ops-1", "role": "operaciones"},
        ],
    )


def downgrade() -> None:
    op.drop_table("users")

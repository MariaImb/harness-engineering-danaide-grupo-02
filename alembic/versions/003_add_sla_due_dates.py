"""Add SLA due dates to tickets and backfill existing rows (spec 002, R11).

Revision ID: 003
Revises: 002
Create Date: 2026-12-18
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from app.sla import due_dates

revision: str = "003"
down_revision: str | None = "002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

COLUMNS = ("first_response_due_at", "resolution_due_at")


def upgrade() -> None:
    for name in COLUMNS:
        op.add_column("tickets", sa.Column(name, sa.DateTime(timezone=True), nullable=True))

    conn = op.get_bind()
    rows = conn.execute(sa.text("SELECT id, priority, created_at FROM tickets")).all()
    for row in rows:
        first_response, resolution = due_dates(row.created_at, row.priority)
        conn.execute(
            sa.text(
                "UPDATE tickets SET first_response_due_at = :first_response, "
                "resolution_due_at = :resolution WHERE id = :id"
            ),
            {"first_response": first_response, "resolution": resolution, "id": row.id},
        )

    for name in COLUMNS:
        op.alter_column("tickets", name, nullable=False)


def downgrade() -> None:
    for name in reversed(COLUMNS):
        op.drop_column("tickets", name)

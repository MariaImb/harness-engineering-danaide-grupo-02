"""Spec 002 — R11: la migración 003 asigna vencimientos a los tickets que ya existían (T3)."""

import os
import uuid
from datetime import datetime

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text

from app.sla import BUSINESS_TZ, due_dates
from tests.conftest import TEST_DATABASE_URL


def _alembic(action, revision: str) -> None:
    cfg = Config("alembic.ini")
    previous = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = TEST_DATABASE_URL
    try:
        action(cfg, revision)
    finally:
        if previous is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = previous


def test_r11_migration_backfills_due_dates_for_existing_tickets(engine) -> None:
    old_tickets = {
        uuid.uuid4(): ("urgente", datetime(2027, 1, 4, 17, 30, tzinfo=BUSINESS_TZ)),
        uuid.uuid4(): ("media", datetime(2027, 1, 9, 11, 0, 0, 500000, tzinfo=BUSINESS_TZ)),
    }
    _alembic(command.downgrade, "002")
    try:
        with engine.begin() as conn:
            for ticket_id, (priority, created_at) in old_tickets.items():
                conn.execute(
                    text(
                        "INSERT INTO tickets (id, client, category, priority, description, "
                        "created_at) VALUES (:id, 'Acme Sintética', 'Accesos', :priority, "
                        "'Ticket previo a MDA-4', :created_at)"
                    ),
                    {"id": ticket_id, "priority": priority, "created_at": created_at},
                )
    finally:
        _alembic(command.upgrade, "head")

    with engine.connect() as conn:
        for ticket_id, (priority, created_at) in old_tickets.items():
            row = conn.execute(
                text(
                    "SELECT first_response_due_at, resolution_due_at FROM tickets WHERE id = :id"
                ),
                {"id": ticket_id},
            ).one()
            assert (row.first_response_due_at, row.resolution_due_at) == due_dates(
                created_at, priority
            )

    columns = {c["name"]: c for c in inspect(engine).get_columns("tickets")}
    assert columns["first_response_due_at"]["nullable"] is False
    assert columns["resolution_due_at"]["nullable"] is False

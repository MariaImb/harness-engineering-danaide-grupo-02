"""Reloj de la app (spec 002): una dependencia que los tests reemplazan por un instante fijo."""

from datetime import UTC, datetime


def get_now() -> datetime:
    return datetime.now(UTC)

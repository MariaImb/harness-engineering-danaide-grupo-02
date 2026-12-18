"""Spec 002 — R1, R2, R5, R6: horas hábiles (T1). Función pura, sin base."""

from datetime import UTC, datetime

import pytest

from app.sla import BUSINESS_TZ, SLA_HOURS, add_business_hours, due_dates


def ba(day: int, hour: int, minute: int = 0, month: int = 1) -> datetime:
    """Instante en hora de Buenos Aires. Enero de 2027: el 4 es lunes."""
    return datetime(2027, month, day, hour, minute, tzinfo=BUSINESS_TZ)


# Las seis filas de la sección «Ejemplos» del spec 002.
EXAMPLES = [
    (ba(4, 10), "urgente", ba(4, 11), ba(4, 14)),
    (ba(4, 17, 30), "urgente", ba(5, 9, 30), ba(5, 12, 30)),
    (ba(4, 18), "urgente", ba(5, 10), ba(5, 13)),
    (ba(8, 17), "alta", ba(11, 12), ba(13, 14)),
    (ba(9, 11), "media", ba(11, 17), ba(20, 18)),
    (ba(4, 8), "baja", ba(6, 15), ba(21, 12)),
]


def test_r1_sla_hours_table_per_priority() -> None:
    assert SLA_HOURS == {
        "urgente": (1, 4),
        "alta": (4, 24),
        "media": (8, 72),
        "baja": (24, 120),
    }


def test_r2_business_tz_is_buenos_aires() -> None:
    assert str(BUSINESS_TZ) == "America/Argentina/Buenos_Aires"


@pytest.mark.parametrize(
    ("start", "expected"),
    [
        (ba(4, 9), ba(4, 10)),  # 9:00 cuenta (inclusive)
        (ba(4, 8, 59), ba(4, 10)),  # antes de las 9 no cuenta
        (ba(4, 18), ba(5, 10)),  # 18:00 no cuenta (exclusive)
        (ba(9, 10), ba(11, 10)),  # sábado no cuenta
        (ba(10, 10), ba(11, 10)),  # domingo no cuenta
    ],
)
def test_r2_only_weekdays_from_9_to_18_count(start: datetime, expected: datetime) -> None:
    assert add_business_hours(start, 1) == expected


def test_r2_accepts_utc_input_and_counts_in_buenos_aires() -> None:
    start_utc = datetime(2027, 1, 4, 13, 0, tzinfo=UTC)  # 10:00 en Buenos Aires
    assert add_business_hours(start_utc, 1) == ba(4, 11)


def test_r5_creation_outside_hours_starts_at_next_business_opening() -> None:
    assert add_business_hours(ba(8, 20), 2) == ba(11, 11)  # viernes 20:00 → lunes 9:00 + 2h


def test_r6_continues_next_business_day_when_day_ends() -> None:
    assert add_business_hours(ba(4, 17), 3) == ba(5, 11)


def test_r6_due_exactly_at_18_stays_on_same_day() -> None:
    assert add_business_hours(ba(4, 9), 9) == ba(4, 18)


def test_r6_keeps_minutes_and_seconds_across_days() -> None:
    start = datetime(2027, 1, 4, 17, 15, 42, tzinfo=BUSINESS_TZ)
    expected = datetime(2027, 1, 5, 9, 15, 42, tzinfo=BUSINESS_TZ)
    assert add_business_hours(start, 1) == expected


@pytest.mark.parametrize(("created", "priority", "first_response", "resolution"), EXAMPLES)
def test_r6_spec_examples(
    created: datetime, priority: str, first_response: datetime, resolution: datetime
) -> None:
    assert due_dates(created, priority) == (first_response, resolution)

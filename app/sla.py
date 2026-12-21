"""SLA por prioridad (spec 002): plazos y suma de horas hábiles."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

BUSINESS_TZ = ZoneInfo("America/Argentina/Buenos_Aires")
OPENING = time(9, 0)
CLOSING = time(18, 0)

# Prioridad → (horas hábiles de primera respuesta, horas hábiles de resolución). Spec 002 R1.
SLA_HOURS: dict[str, tuple[int, int]] = {
    "urgente": (1, 4),
    "alta": (4, 24),
    "media": (8, 72),
    "baja": (24, 120),
}


def _at(moment: datetime, clock: time) -> datetime:
    return moment.replace(hour=clock.hour, minute=clock.minute, second=0, microsecond=0)


def _next_opening(moment: datetime) -> datetime:
    return _at(moment + timedelta(days=1), OPENING)


def add_business_hours(start: datetime, hours: int) -> datetime:
    """Suma `hours` horas hábiles a `start` (con zona horaria). Devuelve hora de Buenos Aires.

    Hábil: lunes a viernes, de 9:00 inclusive a 18:00 exclusive. Si el plazo se cumple justo a
    las 18:00, vence a las 18:00 de ese día.
    """
    if start.tzinfo is None:
        raise ValueError("start must be timezone-aware")
    current = start.astimezone(BUSINESS_TZ)
    remaining = timedelta(hours=hours)
    while True:
        if current.weekday() >= 5:
            current = _next_opening(current)
            continue
        opening, closing = _at(current, OPENING), _at(current, CLOSING)
        if current < opening:
            current = opening
        if current >= closing:
            current = _next_opening(current)
            continue
        if current + remaining <= closing:
            return current + remaining
        remaining -= closing - current
        current = _next_opening(current)


def due_dates(created_at: datetime, priority: str) -> tuple[datetime, datetime]:
    """Vencimientos de primera respuesta y de resolución, truncados a segundos (R3, R4, R8)."""
    first_response_hours, resolution_hours = SLA_HOURS[priority]
    return (
        add_business_hours(created_at, first_response_hours).replace(microsecond=0),
        add_business_hours(created_at, resolution_hours).replace(microsecond=0),
    )

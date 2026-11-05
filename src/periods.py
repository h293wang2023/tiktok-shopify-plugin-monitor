"""Fixed two-week reporting periods (Monday to the Sunday 13 days later)."""

from datetime import date, timedelta

# All periods are counted from this Monday, so period boundaries never move.
ANCHOR = date(2026, 1, 5)
PERIOD_DAYS = 14

MVP_PERIODS = 9  # ~18 weeks classified and summarized
RECURRENCE_PERIODS = 6  # earlier periods classified too, only to judge "recurring"
CLUSTER_PERIODS = 26  # ~12 months of 1-3 star reviews, used for clustering only


def period_start(d: date) -> date:
    """Return the first day of the period that contains d."""
    offset = (d - ANCHOR).days // PERIOD_DAYS
    return ANCHOR + timedelta(days=offset * PERIOD_DAYS)


def period_end(start: date) -> date:
    """Return the last day (Sunday) of the period starting on start."""
    return start + timedelta(days=PERIOD_DAYS - 1)


def complete_periods(n: int, today: date | None = None) -> list[date]:
    """Return the start dates of the n most recent finished periods, oldest first."""
    today = today or date.today()
    current = period_start(today)
    return [current - timedelta(days=PERIOD_DAYS * i) for i in range(n, 0, -1)]

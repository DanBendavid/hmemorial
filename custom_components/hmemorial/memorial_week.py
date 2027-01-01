"""Yahrzeit weeks bounded by consecutive Friday candle-lighting times."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from functools import lru_cache

from hdate import Location, Zmanim


@dataclass(frozen=True)
class MemorialWeek:
    """An inclusive Shabbat entrance and an exclusive next Shabbat entrance."""

    start: datetime
    end: datetime
    dates: tuple[date, ...]


@lru_cache(maxsize=256)
def _shabbat_entrance(friday: date, location: Location, offset: int) -> datetime:
    """Use Friday sunset minus the configured candle-lighting offset.

    Calculate this directly instead of using a holiday candle-lighting time:
    the boundary is always the entrance of Shabbat, including on a Yom Tov.
    """
    sunset = Zmanim(date=friday, location=location).shkia.local
    if sunset.date() != friday:
        raise ValueError("Friday sunset is unavailable for the configured location")
    return sunset - timedelta(minutes=offset)


def get_memorial_week(now: datetime, location: Location, offset: int) -> MemorialWeek:
    """Return the Shabbat-to-Shabbat week containing the supplied instant."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("An aware datetime is required")
    local_now = now.astimezone(location.timezone)
    friday = local_now.date() - timedelta(days=(local_now.weekday() - 4) % 7)
    start = _shabbat_entrance(friday, location, offset)
    if local_now < start:
        friday -= timedelta(days=7)
        start = _shabbat_entrance(friday, location, offset)
    # Compute each entrance separately: sunset and UTC offsets vary each week.
    end = _shabbat_entrance(friday + timedelta(days=7), location, offset)
    saturday = friday + timedelta(days=1)
    return MemorialWeek(
        start, end, tuple(saturday + timedelta(days=i) for i in range(7))
    )

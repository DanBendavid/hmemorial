"""Shared, versioned storage for user-managed memorials and birthdays."""

from __future__ import annotations

import asyncio
import csv
import logging
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

from hdate import HebrewDate
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.file import WriteError
from homeassistant.util.json import SerializationError

from .const import DOMAIN, FILE_PATH_BIRTHDAY, FILE_PATH_MEMORIAL

_LOGGER = logging.getLogger(__name__)
STORAGE_KEY = f"{DOMAIN}.entries"
SIGNAL_ENTRIES_UPDATED = f"{DOMAIN}_entries_updated"


class EntryValidationError(ValueError):
    """An invalid field, safe to expose without including personal data."""

    def __init__(self, field: str, code: str = "invalid_date") -> None:
        super().__init__(code)
        self.field = field
        self.code = code


class EntryConflictError(ValueError):
    """A stale revision must not overwrite another user's changes."""


def _integer(value: Any, field: str, minimum: int, maximum: int) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise EntryValidationError(field)
    return value


def _civil_date(value: Any) -> date:
    try:
        if not isinstance(value, str):
            raise TypeError
        result = date.fromisoformat(value)
        if result.isoformat() != value or result > dt_util.now().date():
            raise ValueError
        return result
    except (ValueError, TypeError) as err:
        raise EntryValidationError("date") from err


def hebrew_date(record: dict[str, Any]) -> HebrewDate:
    """Resolve a Hebrew date; an unknown year stays unknown in storage."""
    years = (
        [record["hebrew_year"]]
        if record["hebrew_year"]
        else [5785, 5784, *range(5786, 5805)]
    )
    for year in years:
        try:
            result = HebrewDate(
                year=year, month=record["hebrew_month"], day=record["hebrew_day"]
            )
            result.to_gdate()
            return result
        except (ValueError, TypeError, OverflowError):
            continue
    raise EntryValidationError("hebrew_day")


def validate_entry(data: dict[str, Any]) -> dict[str, Any]:
    """Validate input and derive the memorial date using hdate, once."""
    kind = data.get("kind")
    if kind not in ("memorial", "birthday"):
        raise EntryValidationError("kind", "invalid_kind")
    name = data.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 160:
        raise EntryValidationError("name", "invalid_name")
    record: dict[str, Any] = {"kind": kind, "name": name.strip()}
    calendar = "gregorian" if kind == "birthday" else data.get("calendar", "gregorian")
    if calendar not in ("gregorian", "hebrew"):
        raise EntryValidationError("calendar", "invalid_calendar")
    record["calendar"] = calendar
    if calendar == "gregorian":
        civil = _civil_date(data.get("date"))
        record["date"] = civil.isoformat()
        if kind == "birthday":
            return record
        after_night = data.get("after_night", False)
        if type(after_night) is not bool:
            raise EntryValidationError("after_night", "invalid_date")
        record["after_night"] = after_night
        try:
            converted = HebrewDate.from_gdate(civil + timedelta(days=int(after_night)))
        except (ValueError, OverflowError) as err:
            raise EntryValidationError("date") from err
        record.update(
            hebrew_day=converted.day,
            hebrew_month=int(converted.month),
            hebrew_year=converted.year,
        )
    else:
        record.update(
            hebrew_day=_integer(data.get("hebrew_day"), "hebrew_day", 1, 30),
            hebrew_month=_integer(data.get("hebrew_month"), "hebrew_month", 1, 14),
            hebrew_year=None,
        )
        if data.get("hebrew_year") not in (None, ""):
            record["hebrew_year"] = _integer(
                data["hebrew_year"], "hebrew_year", 1, 9999
            )
        converted = hebrew_date(record)
        # A Hebrew day can already have begun at night while its daytime civil
        # date is still tomorrow. This is the same upper bound allowed by a
        # Gregorian date of today with after_night=True; no death time was given.
        if record[
            "hebrew_year"
        ] and converted.to_gdate() > dt_util.now().date() + timedelta(days=1):
            raise EntryValidationError("hebrew_year")
    return record


def import_legacy_entries(hass: HomeAssistant) -> dict[str, Any]:
    """Import valid lines once; keep originals and report rejected line numbers."""
    records = []
    errors = []
    for kind, relative in (
        ("memorial", FILE_PATH_MEMORIAL),
        ("birthday", FILE_PATH_BIRTHDAY),
    ):
        path = Path(hass.config.path(relative))
        if not path.exists():
            continue
        # An I/O error prevents migration from being committed as successful.
        with path.open(
            encoding="utf-8-sig", errors="surrogateescape", newline=""
        ) as source:
            reader = csv.reader(source)
            for parts in reader:
                if not parts or not any(p.strip() for p in parts):
                    continue
                if [p.strip().lower() for p in parts] in (
                    ["name", "day", "month", "year"],
                    ["name", "yyyy-mm-dd"],
                ):
                    continue
                try:
                    # Preserve undecodable bytes in the original file, reject
                    # only their CSV record, and continue reading the next one.
                    for field in parts:
                        field.encode("utf-8")
                    data: dict[str, Any] = {"name": parts[0], "kind": kind}
                    if kind == "birthday" and len(parts) == 2:
                        data["date"] = parts[1].strip()
                    elif kind == "memorial" and len(parts) == 4:
                        data.update(
                            calendar="hebrew",
                            hebrew_day=int(parts[1]),
                            hebrew_month=int(parts[2]),
                            hebrew_year=int(parts[3]) if parts[3].strip() else None,
                        )
                    else:
                        raise ValueError
                    records.append(
                        {**validate_entry(data), "id": uuid4().hex, "revision": 1}
                    )
                except (ValueError, TypeError, OverflowError):
                    errors.append({"file": path.name, "line": reader.line_num})
    if errors:
        _LOGGER.warning(
            "HMemorial: %s legacy lines could not be imported; original files are unchanged",
            len(errors),
        )
    return {"records": records, "import_errors": errors}


class EntryStore(Store):
    """Surface disk failures instead of acknowledging an unsaved user edit."""

    async def _async_write_data(self, *args: Any, **kwargs: Any) -> None:
        try:
            await super()._async_write_data(*args, **kwargs)
        except (WriteError, SerializationError) as err:
            # Store normally logs these errors and returns successfully.
            raise OSError("Unable to persist HMemorial entries") from err


class EventStore:
    """A single source shared by every configured instance of the integration."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store = EntryStore(hass, 1, STORAGE_KEY, private=True, atomic_writes=True)
        self._lock = asyncio.Lock()
        self._data: dict[str, Any] | None = None

    async def async_load(self) -> None:
        async with self._lock:
            if self._data is not None:
                return
            data = await self._store.async_load()
            if data is None:
                data = await self.hass.async_add_executor_job(
                    import_legacy_entries, self.hass
                )
                await self._store.async_save(data)
            if not isinstance(data, dict) or not isinstance(data.get("records"), list):
                raise TypeError("Invalid HMemorial storage")
            # Fail instead of silently replacing damaged data with an empty list.
            identifiers = set()
            for record in data["records"]:
                validate_entry(record)
                if (
                    not isinstance(record.get("id"), str)
                    or record["id"] in identifiers
                    or type(record.get("revision")) is not int
                    or record["revision"] < 1
                ):
                    raise ValueError("Invalid HMemorial entry metadata")
                identifiers.add(record["id"])
            self._data = data

    def snapshot(self) -> dict[str, Any]:
        assert self._data is not None
        return deepcopy(self._data)

    async def async_save(
        self,
        data: dict[str, Any],
        entry_id: str | None = None,
        revision: int | None = None,
    ) -> dict[str, Any]:
        record = validate_entry(data)
        async with self._lock:
            updated = self.snapshot()
            if entry_id is None:
                record.update(id=uuid4().hex, revision=1)
                updated["records"].append(record)
            else:
                index = next(
                    (
                        i
                        for i, item in enumerate(updated["records"])
                        if item["id"] == entry_id
                    ),
                    None,
                )
                if index is None:
                    raise KeyError(entry_id)
                previous = updated["records"][index]
                if revision != previous["revision"]:
                    raise EntryConflictError
                record.update(id=entry_id, revision=previous["revision"] + 1)
                updated["records"][index] = record
            # Publish only after a successful disk write; failures leave memory intact.
            await self._store.async_save(updated)
            self._data = updated
        async_dispatcher_send(self.hass, SIGNAL_ENTRIES_UPDATED)
        return deepcopy(record)

    async def async_delete(self, entry_id: str, revision: int) -> None:
        async with self._lock:
            updated = self.snapshot()
            previous = next(
                (item for item in updated["records"] if item["id"] == entry_id), None
            )
            if previous is None:
                raise KeyError(entry_id)
            if revision != previous["revision"]:
                raise EntryConflictError
            updated["records"] = [
                item for item in updated["records"] if item["id"] != entry_id
            ]
            await self._store.async_save(updated)
            self._data = updated
        async_dispatcher_send(self.hass, SIGNAL_ENTRIES_UPDATED)

    def sensor_data(self) -> dict[str, list[dict[str, Any]]]:
        result: dict[str, list[dict[str, Any]]] = {"memorial": [], "birthday": []}
        for record in self.snapshot()["records"]:
            item = {"id": record["id"], "name": record["name"], "type": record["kind"]}
            if record["kind"] == "memorial":
                converted = hebrew_date(record)
                item.update(date=converted.to_gdate(), hdate=converted)
            else:
                item["date"] = date.fromisoformat(record["date"])
            result[record["kind"]].append(item)
        return result


async def async_get_event_store(hass: HomeAssistant) -> EventStore:
    data = hass.data.setdefault(DOMAIN, {})
    if "_event_store" not in data:
        data["_event_store"] = EventStore(hass)
    store = data["_event_store"]
    await store.async_load()
    return store

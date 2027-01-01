"""User data migration, date conversion and persistent CRUD behavior."""

import asyncio
from datetime import date, datetime, timedelta
from unittest.mock import AsyncMock, Mock, patch

import pytest
from hdate import HebrewDate
from homeassistant.config_entries import ConfigEntryState
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from homeassistant.util.file import WriteError
from pytest_homeassistant.common import MockConfigEntry

from custom_components.hmemorial import async_setup_entry
from custom_components.hmemorial.config_flow import HmemorialOptionsFlowHandler
from custom_components.hmemorial.const import (
    DOMAIN,
    FILE_PATH_BIRTHDAY,
    FILE_PATH_MEMORIAL,
)
from custom_components.hmemorial.coordinator import HmemorialDataUpdateCoordinator
from custom_components.hmemorial.storage import (
    STORAGE_KEY,
    EntryConflictError,
    EntryStore,
    EntryValidationError,
    EventStore,
    async_get_event_store,
    import_legacy_entries,
    validate_entry,
)
from custom_components.hmemorial.websocket import async_register_commands


def memorial(**changes):
    return {
        "kind": "memorial",
        "name": "Example",
        "calendar": "gregorian",
        "date": "1996-01-27",
        **changes,
    }


@pytest.mark.parametrize(
    "civil,night,expected",
    [
        ("1996-01-27", False, (5756, 5, 6)),
        ("1996-01-27", True, (5756, 5, 7)),
        ("2023-09-15", False, (5783, 14, 29)),
        ("2023-09-15", True, (5784, 1, 1)),
        ("2024-02-29", True, None),
    ],
)
def test_gregorian_conversion_and_nightfall(civil, night, expected):
    record = validate_entry(memorial(date=civil, after_night=night))
    if expected is not None:
        assert (
            record["hebrew_year"],
            record["hebrew_month"],
            record["hebrew_day"],
        ) == expected
    else:
        assert record["hebrew_day"] == HebrewDate.from_gdate(date(2024, 3, 1)).day
    assert record["date"] == civil  # The source civil date never changes.
    assert record["after_night"] is night


@pytest.mark.parametrize(
    "changes,field",
    [
        ({"name": "  "}, "name"),
        ({"name": "x" * 161}, "name"),
        ({"date": "2023-02-29"}, "date"),
        ({"date": "9999-12-31"}, "date"),
        ({"after_night": "false"}, "after_night"),
        (
            {
                "calendar": "hebrew",
                "hebrew_day": 30,
                "hebrew_month": 4,
                "hebrew_year": 5785,
            },
            "hebrew_day",
        ),
        (
            {
                "calendar": "hebrew",
                "hebrew_day": 1,
                "hebrew_month": 7,
                "hebrew_year": 5785,
            },
            "hebrew_day",
        ),
        ({"calendar": "hebrew", "hebrew_day": True, "hebrew_month": 1}, "hebrew_day"),
    ],
)
def test_invalid_entries_are_rejected(changes, field):
    with pytest.raises(EntryValidationError) as raised:
        validate_entry(memorial(**changes))
    assert raised.value.field == field


def test_unknown_year_and_leap_months_are_kept():
    result = validate_entry(memorial(calendar="hebrew", hebrew_day=30, hebrew_month=7))
    assert result["hebrew_year"] is None
    assert result["hebrew_month"] == 7
    assert "date" not in result


def test_birthday_has_no_nightfall_or_hebrew_conversion():
    result = validate_entry(
        {
            "kind": "birthday",
            "name": " Example ",
            "date": "1975-05-15",
            "after_night": True,
            "calendar": "hebrew",
        }
    )
    assert result == {
        "kind": "birthday",
        "name": "Example",
        "calendar": "gregorian",
        "date": "1975-05-15",
    }


def test_migration_reports_bad_lines_and_preserves_originals(hass, tmp_path):
    hass.config.config_dir = str(tmp_path)
    source = tmp_path / FILE_PATH_MEMORIAL
    source.parent.mkdir(parents=True)
    contents = b'Name, day, month, year\r\n"Example, Junior", 6, 5, 5756\r\nBroken, 30, 4, 5785\r\nUnknown, 30, 7, \r\n'
    source.write_bytes(contents)
    birthday = tmp_path / FILE_PATH_BIRTHDAY
    birthday.write_text("Example, 1975-05-15\n", encoding="utf-8")
    result = import_legacy_entries(hass)
    assert len(result["records"]) == 3
    assert result["records"][0]["name"] == "Example, Junior"
    assert result["import_errors"] == [{"file": "data_memorial.txt", "line": 3}]
    assert source.read_bytes() == contents


async def test_migration_skips_bad_utf8_without_blocking_setup(hass, tmp_path):
    """One undecodable name must not hide valid rows or the other input file."""
    hass.config.config_dir = str(tmp_path)
    source = tmp_path / FILE_PATH_MEMORIAL
    source.parent.mkdir(parents=True)
    contents = (
        b"\xef\xbb\xbfFirst, 6, 5, 5756\r\nBad\xff, 1, 1, 5700\r\nLast, 7, 5, 5756\r\n"
    )
    source.write_bytes(contents)
    birthday = tmp_path / FILE_PATH_BIRTHDAY
    birthday.write_text("Birthday, 1975-05-15\n", encoding="utf-8")
    store = await async_get_event_store(hass)
    snapshot = store.snapshot()
    assert [r["name"] for r in snapshot["records"]] == ["First", "Last", "Birthday"]
    assert snapshot["import_errors"] == [{"file": "data_memorial.txt", "line": 2}]
    assert source.read_bytes() == contents
    # Startup can still initialize the store when no row in one file is decodable.
    source.write_bytes(b"Bad\xff, 1, 1, 5700\n")
    result = import_legacy_entries(hass)
    assert [r["kind"] for r in result["records"]] == ["birthday"]
    assert result["import_errors"] == [{"file": "data_memorial.txt", "line": 1}]


@pytest.mark.parametrize("today", [date(2027, 1, 1), date(2023, 9, 15)])
def test_current_after_nightfall_date_is_valid_in_both_calendars(today):
    """Direct Hebrew input may legitimately map to the next civil day."""
    now = datetime.combine(today, datetime.min.time(), tzinfo=dt_util.UTC).replace(
        hour=22
    )
    with patch("custom_components.hmemorial.storage.dt_util.now", return_value=now):
        gregorian = validate_entry(memorial(date=today.isoformat(), after_night=True))
        hebrew = validate_entry(
            {
                "kind": "memorial",
                "name": "Example",
                "calendar": "hebrew",
                **{
                    key: gregorian[key]
                    for key in ("hebrew_day", "hebrew_month", "hebrew_year")
                },
            }
        )
        assert all(
            gregorian[key] == hebrew[key]
            for key in ("hebrew_day", "hebrew_month", "hebrew_year")
        )
        future = HebrewDate.from_gdate(today + timedelta(days=2))
        with pytest.raises(EntryValidationError):
            validate_entry(
                memorial(
                    calendar="hebrew",
                    hebrew_day=future.day,
                    hebrew_month=int(future.month),
                    hebrew_year=future.year,
                )
            )
        with pytest.raises(EntryValidationError):
            validate_entry(memorial(date=(today + timedelta(days=1)).isoformat()))


async def test_store_crud_restart_and_concurrent_conflict(hass, hass_storage):
    store = await async_get_event_store(hass)
    record = await store.async_save(memorial(after_night=True))
    assert store.sensor_data()["memorial"][0]["hdate"].day == 7
    results = await asyncio.gather(
        store.async_save(memorial(name="First"), record["id"], 1),
        store.async_save(memorial(name="Second"), record["id"], 1),
        return_exceptions=True,
    )
    assert sum(isinstance(item, EntryConflictError) for item in results) == 1
    restarted = EventStore(hass)
    await restarted.async_load()
    assert restarted.snapshot() == store.snapshot()
    record = restarted.snapshot()["records"][0]
    with pytest.raises(EntryConflictError):
        await restarted.async_delete(record["id"], 1)
    await restarted.async_delete(record["id"], 2)
    assert restarted.snapshot()["records"] == []
    assert hass_storage[STORAGE_KEY]["data"]["records"] == []


async def test_import_only_once_even_after_all_entries_deleted(hass, hass_storage):
    legacy = {
        "records": [{**validate_entry(memorial()), "id": "legacy", "revision": 1}],
        "import_errors": [],
    }
    with patch(
        "custom_components.hmemorial.storage.import_legacy_entries", return_value=legacy
    ) as importer:
        store = await async_get_event_store(hass)
        await store.async_delete("legacy", 1)
        fresh = EventStore(hass)
        await fresh.async_load()
    importer.assert_called_once()
    assert fresh.snapshot()["records"] == []


async def test_failed_write_leaves_memory_and_sensors_unchanged(hass):
    store = await async_get_event_store(hass)
    with (
        patch.object(
            store._store, "_async_write_data", side_effect=OSError("disk full")
        ),
        pytest.raises(OSError),
    ):
        await store.async_save(memorial())
    assert store.snapshot()["records"] == []


async def test_homeassistant_write_error_is_not_swallowed(hass):
    store = EntryStore(hass, 1, "hmemorial.test_write_error")
    with (
        patch(
            "homeassistant.helpers.storage.Store._async_write_data",
            side_effect=WriteError("disk full"),
        ),
        pytest.raises(OSError),
    ):
        await store.async_save({"records": []})


async def test_coordinator_reads_the_shared_store(hass):
    store = await async_get_event_store(hass)
    await store.async_save(
        {"kind": "birthday", "name": "Example", "date": "1975-05-15"}
    )
    coordinator = HmemorialDataUpdateCoordinator(hass, Mock())
    result = await coordinator._async_update_data()
    assert result["birthday"][0]["date"] == date(1975, 5, 15)


async def test_saved_entries_refresh_every_instance_and_unload_cleans_listeners(hass):
    """The real setup path subscribes each coordinator to the shared edits."""
    entries = [MockConfigEntry(domain=DOMAIN, data={}, options={}) for _ in range(2)]
    with patch.object(
        hass.config_entries, "async_forward_entry_setups", new=AsyncMock()
    ):
        for entry in entries:
            entry.add_to_hass(hass)
            entry._async_set_state(hass, ConfigEntryState.SETUP_IN_PROGRESS, None)
            assert await async_setup_entry(hass, entry)
    store = await async_get_event_store(hass)
    record = await store.async_save(memorial(after_night=True))
    await hass.async_block_till_done()
    for entry in entries:
        coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
        assert coordinator.data["memorial"][0]["hdate"].day == 7
        await entry._async_process_on_unload(hass)
    await store.async_delete(record["id"], 1)
    await hass.async_block_till_done()


async def test_options_gregorian_after_nightfall_and_invalid_date(hass):
    flow = HmemorialOptionsFlowHandler()
    flow.hass = hass
    await flow.async_step_add_entry({"kind": "memorial", "calendar": "gregorian"})
    result = await flow.async_step_entry(
        {"name": "Example", "date": "2023-02-29", "after_night": True}
    )
    assert result["errors"] == {"base": "invalid_date"}
    result = await flow.async_step_entry(
        {"name": "Example", "date": "1996-01-27", "after_night": True}
    )
    assert result["description_placeholders"]["date"] == "7/5/5756"
    assert (await flow.async_step_entry_confirm({}))["reason"] == "entry_saved"
    record = (await async_get_event_store(hass)).snapshot()["records"][0]
    assert record["after_night"] is True and record["date"] == "1996-01-27"


async def test_options_add_hebrew_edit_clear_year_and_delete(hass):
    entry = MockConfigEntry(domain=DOMAIN, data={}, options={"language": "fr"})
    entry.add_to_hass(hass)
    flow = HmemorialOptionsFlowHandler()
    flow.hass = hass
    flow.handler = entry.entry_id
    result = await flow.async_step_init()
    assert result["type"] == "menu"
    await flow.async_step_add_entry({"kind": "memorial", "calendar": "hebrew"})
    result = await flow.async_step_entry(
        {"name": "Example", "hebrew_day": 6, "hebrew_month": "5", "hebrew_year": 5756}
    )
    assert result["step_id"] == "entry_confirm"
    result = await flow.async_step_entry_confirm({})
    assert result["reason"] == "entry_saved"
    store = await async_get_event_store(hass)
    record = store.snapshot()["records"][0]
    await flow.async_step_edit_entry({"entry_id": record["id"]})
    await flow.async_step_entry(
        {"name": "Edited", "hebrew_day": 6, "hebrew_month": "5"}
    )
    await flow.async_step_entry_confirm({})
    assert store.snapshot()["records"][0]["hebrew_year"] is None
    await flow.async_step_delete_entry({"entry_id": record["id"]})
    assert store.snapshot()["records"]
    await flow.async_step_delete_confirm({})
    assert store.snapshot()["records"] == []
    assert entry.options == {"language": "fr"}


@pytest.mark.parametrize(
    "kind,step_id", [("memorial", "memorials"), ("birthday", "birthdays")]
)
async def test_native_management_separates_categories(hass, kind, step_id):
    store = await async_get_event_store(hass)
    death = await store.async_save(memorial(name="Death"))
    birthday = await store.async_save(
        {"kind": "birthday", "name": "Birthday", "date": "1975-05-15"}
    )
    own, other = (death, birthday) if kind == "memorial" else (birthday, death)
    flow = HmemorialOptionsFlowHandler()
    flow.hass = hass
    result = await flow.async_step_init()
    assert result["menu_options"] == ["settings", "memorials", "birthdays"]
    result = await getattr(flow, f"async_step_{step_id}")()
    assert result["step_id"] == step_id
    selection = await flow.async_step_edit_entry()
    selector = next(iter(selection["data_schema"].schema.values()))
    assert selector.config["options"] == [
        {"value": own["id"], "label": f"{own['name']} — {own['date']}"}
    ]
    result = await flow.async_step_delete_entry({"entry_id": other["id"]})
    assert result["reason"] == "entry_not_found"
    assert len(store.snapshot()["records"]) == 2
    if kind == "birthday":
        result = await flow.async_step_add_entry()
        assert result["step_id"] == "entry"
    else:
        result = await flow.async_step_add_entry()
        assert set(result["data_schema"].schema) == {"calendar"}
        await flow.async_step_add_entry({"calendar": "gregorian"})
    await flow.async_step_entry(
        {
            "name": "New entry",
            "date": "1996-01-27",
            **({"after_night": True} if kind == "memorial" else {}),
        }
    )
    await flow.async_step_entry_confirm({})
    assert store.snapshot()["records"][-1]["kind"] == kind


async def test_empty_category_does_not_show_entries_of_other_kind(hass):
    store = await async_get_event_store(hass)
    await store.async_save(memorial())
    flow = HmemorialOptionsFlowHandler()
    flow.hass = hass
    await flow.async_step_birthdays()
    assert (await flow.async_step_edit_entry())["reason"] == "no_entries"


@pytest.mark.parametrize("kind", ["birthday", "memorial"])
async def test_native_day_month_year_entry_and_edit_defaults(hass, kind):
    flow = HmemorialOptionsFlowHandler()
    flow.hass = hass
    await (
        flow.async_step_birthdays()
        if kind == "birthday"
        else flow.async_step_memorials()
    )
    result = await flow.async_step_add_entry()
    if kind == "memorial":
        result = await flow.async_step_add_entry({"calendar": "gregorian"})
    assert set(result["data_schema"].schema) >= {
        "gregorian_day",
        "gregorian_month",
        "gregorian_year",
    }
    assert "date" not in result["data_schema"].schema
    result = await flow.async_step_entry(
        {
            "name": "Old entry",
            "gregorian_day": 27,
            "gregorian_month": "1",
            "gregorian_year": 1948,
            **({"after_night": True} if kind == "memorial" else {}),
        }
    )
    assert result["step_id"] == "entry_confirm"
    await flow.async_step_entry_confirm({})
    record = (await async_get_event_store(hass)).snapshot()["records"][0]
    assert record["date"] == "1948-01-27"
    result = await flow.async_step_edit_entry({"entry_id": record["id"]})
    markers = {str(marker): marker for marker in result["data_schema"].schema}
    assert markers["gregorian_year"].default() == 1948
    assert markers["gregorian_month"].default() == "1"
    assert markers["gregorian_day"].default() == 27


@pytest.mark.parametrize("year,valid", [(1900, False), (2000, True)])
async def test_native_split_date_validates_leap_years(hass, year, valid):
    flow = HmemorialOptionsFlowHandler()
    flow.hass = hass
    await flow.async_step_birthdays()
    await flow.async_step_add_entry()
    result = await flow.async_step_entry(
        {
            "name": "Leap birthday",
            "gregorian_day": 29,
            "gregorian_month": "2",
            "gregorian_year": year,
        }
    )
    if valid:
        assert result["step_id"] == "entry_confirm"
    else:
        assert result["errors"] == {"base": "invalid_date"}
        assert (await async_get_event_store(hass)).snapshot()["records"] == []


async def test_websocket_crud_preview_and_subscription(hass, hass_ws_client):
    assert await async_setup_component(hass, "websocket_api", {})
    async_register_commands(hass)
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "hmemorial/entries/subscribe"})
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"]["records"] == []
    await client.send_json(
        {
            "id": 2,
            "type": "hmemorial/entries/preview",
            "entry": memorial(after_night=True),
        }
    )
    assert (await client.receive_json())["result"]["hebrew_day"] == 7
    await client.send_json(
        {"id": 3, "type": "hmemorial/entries/save", "entry": memorial()}
    )
    replies = [await client.receive_json(), await client.receive_json()]
    record = next(reply["result"] for reply in replies if reply.get("id") == 3)
    assert any(reply.get("event", {}).get("records") for reply in replies)
    await client.send_json(
        {
            "id": 4,
            "type": "hmemorial/entries/save",
            "entry_id": record["id"],
            "revision": 99,
            "entry": memorial(),
        }
    )
    assert (await client.receive_json())["error"]["code"] == "conflict"
    await client.send_json(
        {
            "id": 5,
            "type": "hmemorial/entries/delete",
            "entry_id": record["id"],
            "revision": 1,
        }
    )
    replies = [await client.receive_json(), await client.receive_json()]
    assert any(reply.get("success") for reply in replies)
    assert any(reply.get("event", {}).get("records") == [] for reply in replies)


async def test_websocket_forbids_non_admin(hass, hass_ws_client, hass_admin_user):
    assert await async_setup_component(hass, "websocket_api", {})
    async_register_commands(hass)
    client = await hass_ws_client(hass)
    hass_admin_user.groups = []
    for msg_id, action, extra in [
        (1, "list", {}),
        (2, "save", {"entry": memorial()}),
        (3, "delete", {"entry_id": "x", "revision": 1}),
        (4, "preview", {"entry": memorial()}),
        (5, "subscribe", {}),
    ]:
        await client.send_json(
            {"id": msg_id, "type": f"hmemorial/entries/{action}", **extra}
        )
        assert (await client.receive_json())["error"]["code"] == "unauthorized"

"""Independent feature controls, upgrade preservation and annual Tekufot."""

from datetime import datetime
from itertools import product
from types import SimpleNamespace
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

import pytest
from hdate import HebrewDate, Location
from hdate.tekufot import Tekufot
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.hmemorial import async_migrate_entry
from custom_components.hmemorial.config_flow import (
    HmemorialConfigFlow,
    HmemorialOptionsFlowHandler,
    _get_data_schema,
    _get_options_schema,
)
from custom_components.hmemorial.const import DOMAIN
from custom_components.hmemorial.coordinator import HmemorialDataUpdateCoordinator
from custom_components.hmemorial.sensor import (
    TEKUFA_NAMES,
    HDatePrayerSensor,
    TekufaSensor,
    async_setup_entry,
)

FEATURES = ("enable_memorial", "enable_birthday", "enable_prayers", "enable_tekufot")


def make_coordinator(hass, entry):
    entry.runtime_data = SimpleNamespace(
        location=Location(timezone="Europe/Paris"), candle_lighting_offset=18
    )
    coordinator = HmemorialDataUpdateCoordinator(hass, entry)
    coordinator.async_set_updated_data({"memorial": [], "birthday": []})
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {"coordinator": coordinator}
    return coordinator


@pytest.mark.parametrize("enabled", list(product([False, True], repeat=4)))
async def test_feature_switches_are_independent(hass, enabled):
    entry = MockConfigEntry(domain=DOMAIN, version=4, data=dict(zip(FEATURES, enabled)))
    entry.add_to_hass(hass)
    make_coordinator(hass, entry)
    add = Mock()
    await async_setup_entry(hass, entry, add)
    sensors = add.call_args.args[0]
    ids = {
        sensor.unique_id.removeprefix(f"hmemorial_{entry.entry_id}_")
        for sensor in sensors
    }
    expected = set()
    for prefix, active in zip(["memorial", "birthday"], enabled[:2]):
        if active:
            expected.update(
                f"{prefix}_{period}" for period in ["today", "tomorrow", "current_week"]
            )
    if enabled[2]:
        expected.update(
            f"{key}_en_diaspora_ashkenazi"
            for key in ["bircat_hachanim", "parasha_hayom", "tahanounim"]
        )
    if enabled[3]:
        expected.update(f"tekufa_{name.lower()}" for name in TEKUFA_NAMES)
    assert ids == expected


@pytest.mark.parametrize("version", [1, 3])
@pytest.mark.parametrize("prayer_only", [False, True])
async def test_migration_preserves_existing_enabled_sensors(hass, version, prayer_only):
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=version,
        data={
            "prayer_only": not prayer_only,
            "enable_memorial": True,
            "language": "fr",
        },
        options={
            "prayer_only": prayer_only,
            "enable_birthday": False,
            "elevation": 120,
        },
    )
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    existing = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        "hmemorial_memorial_today"
        if version < 3
        else f"hmemorial_{entry.entry_id}_memorial_today",
        config_entry=entry,
    )
    assert await async_migrate_entry(hass, entry)
    assert entry.version == 4
    assert entry.data == {
        "language": "fr",
        "enable_memorial": not prayer_only,
        "enable_birthday": False,
        "enable_prayers": True,
        "enable_tekufot": True,
    }
    assert entry.options == {"elevation": 120}
    assert (
        registry.async_get(existing.entity_id).unique_id
        == f"hmemorial_{entry.entry_id}_memorial_today"
    )
    before = (dict(entry.data), dict(entry.options))
    assert await async_migrate_entry(hass, entry)
    assert (entry.data, entry.options) == before


async def test_migration_refuses_a_future_schema(hass):
    entry = MockConfigEntry(domain=DOMAIN, version=5, data={"future": "keep"})
    entry.add_to_hass(hass)
    assert not await async_migrate_entry(hass, entry)
    assert entry.version == 5
    assert entry.data == {"future": "keep"}


async def test_native_forms_expose_four_features_and_keep_options(hass):
    schema = _get_data_schema(hass)
    defaults = schema({"tradition": "ashkenazi", "language": "fr", "diaspora": True})
    assert [defaults[key] for key in FEATURES] == [True, True, True, False]
    assert "prayer_only" not in schema.schema
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=4,
        data={"enable_prayers": True, "enable_tekufot": False},
        options={"enable_prayers": False, "enable_tekufot": True, "language": "he"},
    )
    entry.add_to_hass(hass)
    values = _get_options_schema(hass, entry)({})
    assert values["enable_prayers"] is False
    assert values["enable_tekufot"] is True
    flow = HmemorialOptionsFlowHandler()
    flow.hass = hass
    flow.handler = entry.entry_id
    saved = await flow.async_step_settings(
        dict(zip(FEATURES, [False, False, False, True]))
    )
    assert saved["data"] == {
        **entry.options,
        **dict(zip(FEATURES, [False, False, False, True])),
    }


async def test_second_instance_defaults_to_prayers_without_duplicate_events(hass):
    entry = MockConfigEntry(domain=DOMAIN, version=4)
    entry.add_to_hass(hass)
    flow = HmemorialConfigFlow()
    flow.hass = hass
    result = await flow.async_step_user()
    defaults = result["data_schema"](
        {"tradition": "ashkenazi", "language": "en", "diaspora": True}
    )
    assert [defaults[key] for key in FEATURES] == [False, False, True, False]


@pytest.mark.parametrize("tekufa", TEKUFA_NAMES)
async def test_annual_tekufa_matches_hdate_and_changes_at_new_hebrew_year(hass, tekufa):
    entry = MockConfigEntry(domain=DOMAIN, version=4)
    entry.add_to_hass(hass)
    coordinator = make_coordinator(hass, entry)
    with patch(
        "custom_components.hmemorial.sensor.dt_util.now",
        return_value=datetime(2026, 9, 11, 12, tzinfo=ZoneInfo("Europe/Paris")),
    ):
        sensor = TekufaSensor(coordinator, tekufa, "fr", entry.entry_id)
        before = sensor.state
        assert sensor.available
        assert sensor.native_value == Tekufot(
            date=datetime(2026, 9, 11).date()
        ).get_tekufa(tekufa).strftime("%Y-%m-%d %H:%M")
        assert sensor.extra_state_attributes["hebrew_year"] == 5786
        assert sensor.extra_state_attributes["approximate"] is True
    sensor.async_write_ha_state = Mock()
    with patch(
        "custom_components.hmemorial.sensor.dt_util.now",
        return_value=datetime(2026, 9, 12, 12, tzinfo=ZoneInfo("Europe/Paris")),
    ):
        sensor._handle_coordinator_update()
    assert sensor.extra_state_attributes["hebrew_year"] == 5787
    assert sensor.state != before
    assert sensor.unique_id == f"hmemorial_{entry.entry_id}_tekufa_{tekufa.lower()}"


async def test_tekufa_uses_entry_date_and_recovers_after_calculation_failure(hass):
    entry = MockConfigEntry(domain=DOMAIN, version=4)
    entry.add_to_hass(hass)
    coordinator = make_coordinator(hass, entry)
    with patch(
        "custom_components.hmemorial.sensor.dt_util.now",
        return_value=datetime(2026, 9, 11, 23, tzinfo=ZoneInfo("UTC")),
    ):
        sensor = TekufaSensor(coordinator, "Nissan", "he", entry.entry_id)
        assert (
            sensor.extra_state_attributes["hebrew_year"]
            == HebrewDate.from_gdate(datetime(2026, 9, 12).date()).year
        )
        assert sensor.name == "תקופת ניסן"
        sensor.async_write_ha_state = Mock()
        with patch(
            "custom_components.hmemorial.sensor.Tekufot.get_tekufa",
            side_effect=ValueError("calculation failed"),
        ):
            sensor._handle_coordinator_update()
        assert sensor.available is False
        assert sensor.native_value is None
        sensor._handle_coordinator_update()
        assert sensor.available is True


@pytest.mark.parametrize("enabled", [False, True])
async def test_prayer_keeps_legacy_tekufa_attributes_when_enabled(hass, enabled):
    entry = MockConfigEntry(domain=DOMAIN, version=4)
    entry.add_to_hass(hass)
    coordinator = make_coordinator(hass, entry)
    sensor = HDatePrayerSensor(
        coordinator, "bircat_hachanim", entry_id=entry.entry_id, enable_tekufot=enabled
    )
    sensor.async_write_ha_state = Mock()
    sensor._handle_coordinator_update()
    assert sensor.state not in [None, "Erreur"]
    assert {
        key for key in sensor.extra_state_attributes if key.startswith("tekufa_")
    } == ({f"tekufa_{name.lower()}" for name in TEKUFA_NAMES} if enabled else set())

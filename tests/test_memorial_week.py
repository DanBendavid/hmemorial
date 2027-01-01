"""Shabbat entrance boundaries and weekly Yahrzeit occurrence dates."""

from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

import pytest
from hdate import HebrewDate, Location, Zmanim

from custom_components.hmemorial.memorial_week import get_memorial_week
from custom_components.hmemorial.sensor import BirthdaySensor, MemorialSensor

PARIS = Location(
    name="Paris",
    latitude=48.8566,
    longitude=2.3522,
    timezone="Europe/Paris",
    altitude=35,
    diaspora=True,
)
NEW_YORK = Location(
    name="New York",
    latitude=40.7128,
    longitude=-74.0060,
    timezone="America/New_York",
    altitude=10,
    diaspora=True,
)


def entrance(friday, location=PARIS, offset=18):
    return Zmanim(date=friday, location=location).shkia.local - timedelta(
        minutes=offset
    )


def sensor_for(records=(), location=PARIS, offset=18):
    coordinator = SimpleNamespace(
        data={"memorial": list(records), "birthday": []},
        last_update_success=True,
        config_entry=SimpleNamespace(
            runtime_data=SimpleNamespace(
                location=location, candle_lighting_offset=offset
            )
        ),
    )
    sensor = MemorialSensor(
        coordinator, "memorial_current_week", "Memorial Current Week", within_week=True
    )
    sensor.async_write_ha_state = Mock()
    return sensor


def record_for(occurrence, name):
    current = HebrewDate.from_gdate(occurrence)
    historical = HebrewDate(year=5756, month=current.month, day=current.day)
    return {
        "name": name,
        "hdate": historical,
        "date": historical.to_gdate(),
        "type": "memorial",
    }


def test_week_changes_at_friday_candle_lighting_inclusively():
    friday = date(2027, 1, 1)
    boundary = entrance(friday)
    before = get_memorial_week(boundary - timedelta(microseconds=1), PARIS, 18)
    after = get_memorial_week(boundary, PARIS, 18)
    assert before.dates == tuple(
        date(2026, 12, 26) + timedelta(days=i) for i in range(7)
    )
    assert before.end == boundary
    assert after.start == boundary
    assert after.dates == tuple(date(2027, 1, 2) + timedelta(days=i) for i in range(7))
    assert after.end == entrance(date(2027, 1, 8))


@pytest.mark.parametrize("local_date", [date(2027, 1, d) for d in range(2, 9)])
def test_same_week_is_kept_until_next_shabbat(local_date):
    now = datetime.combine(
        local_date, datetime.min.time(), tzinfo=ZoneInfo("Europe/Paris")
    ).replace(hour=12)
    week = get_memorial_week(now, PARIS, 18)
    assert week.dates[0] == date(2027, 1, 2)
    assert week.dates[-1] == date(2027, 1, 8)
    assert week.start <= now < week.end


def test_next_friday_entrance_starts_the_next_week():
    next_entrance = entrance(date(2027, 1, 8))
    assert get_memorial_week(next_entrance - timedelta(seconds=1), PARIS, 18).dates[
        0
    ] == date(2027, 1, 2)
    assert get_memorial_week(next_entrance, PARIS, 18).dates[0] == date(2027, 1, 9)


def test_configured_candle_lighting_offset_is_used():
    earlier_entrance = entrance(date(2027, 1, 1), offset=40)
    assert get_memorial_week(earlier_entrance, PARIS, 40).dates[0] == date(2027, 1, 2)
    assert get_memorial_week(earlier_entrance, PARIS, 18).dates[0] == date(2026, 12, 26)


def test_each_instance_uses_its_own_location_and_time_zone():
    instant = datetime(2027, 1, 1, 18, tzinfo=UTC)
    assert get_memorial_week(instant, PARIS, 18).dates[0] == date(2027, 1, 2)
    assert get_memorial_week(instant, NEW_YORK, 18).dates[0] == date(2026, 12, 26)
    assert get_memorial_week(
        instant.astimezone(ZoneInfo("Pacific/Auckland")), PARIS, 18
    ) == get_memorial_week(instant, PARIS, 18)


def test_week_uses_each_fridays_actual_sunset_across_dst():
    week = get_memorial_week(datetime(2027, 3, 30, 12, tzinfo=UTC), PARIS, 18)
    assert week.start == entrance(date(2027, 3, 26))
    assert week.end == entrance(date(2027, 4, 2))
    assert week.start.utcoffset() == timedelta(hours=1)
    assert week.end.utcoffset() == timedelta(hours=2)


def test_friday_holiday_still_uses_shabbat_entrance():
    friday = date(2026, 5, 22)
    boundary = entrance(friday)
    week = get_memorial_week(boundary, PARIS, 18)
    assert week.start == boundary
    assert week.dates[0] == date(2026, 5, 23)


@pytest.mark.parametrize(
    "moment,expected_names",
    [
        (entrance(date(2027, 1, 1)) - timedelta(seconds=1), ["Previous Tuesday"]),
        (entrance(date(2027, 1, 1)), ["Tuesday"]),
        (datetime(2027, 1, 6, 12, tzinfo=UTC), ["Tuesday"]),
        (entrance(date(2027, 1, 8)), ["Next Tuesday"]),
    ],
)
def test_tuesday_yahrzeit_is_visible_from_preceding_shabbat(moment, expected_names):
    records = [
        record_for(date(2027, 1, 12), "Next Tuesday"),
        record_for(date(2027, 1, 5), "Tuesday"),
        record_for(date(2026, 12, 29), "Previous Tuesday"),
    ]
    sensor = sensor_for(records)
    with patch(
        "custom_components.hmemorial.sensor.dt_util.utcnow", return_value=moment
    ):
        sensor._handle_coordinator_update()
    assert [
        event["name"] for event in sensor.extra_state_attributes["events"]
    ] == expected_names
    assert sensor.state == 1
    assert sensor.available
    assert sensor.extra_state_attributes["week_start"] == sensor._week.start.isoformat()
    assert sensor.extra_state_attributes["week_end"] == sensor._week.end.isoformat()


def test_occurrences_are_sorted_inside_week_across_hebrew_new_year():
    saturday, tuesday, friday = date(2025, 9, 20), date(2025, 9, 23), date(2025, 9, 26)
    records = [
        record_for(friday, "Friday"),
        record_for(tuesday, "Tuesday"),
        record_for(saturday, "Saturday"),
    ]
    sensor = sensor_for(records)
    with patch(
        "custom_components.hmemorial.sensor.dt_util.utcnow",
        return_value=datetime(2025, 9, 25, 12, tzinfo=UTC),
    ):
        sensor._handle_coordinator_update()
    events = sensor.extra_state_attributes["events"]
    assert [event["name"] for event in events] == ["Saturday", "Tuesday", "Friday"]
    assert [event["gdate_cy"] for event in events] == [
        day.isoformat() for day in (saturday, tuesday, friday)
    ]


def test_birthday_week_is_still_seven_rolling_civil_days():
    sensor = BirthdaySensor(
        Mock(), "birthday_current_week", "Birthday Current Week", within_week=True
    )
    with patch("custom_components.hmemorial.sensor.datetime") as clock:
        clock.now.return_value = datetime(2027, 1, 5, 12)
        assert sensor._get_week_dates() == [
            date(2027, 1, 5) + timedelta(days=i) for i in range(7)
        ]


def test_week_sensor_recovers_if_a_boundary_cannot_be_calculated():
    sensor = sensor_for()
    with patch(
        "custom_components.hmemorial.sensor.get_memorial_week",
        side_effect=ValueError("No sunset"),
    ):
        sensor._handle_coordinator_update()
    assert not sensor.available
    assert "week_start" not in sensor.extra_state_attributes
    with patch(
        "custom_components.hmemorial.sensor.dt_util.utcnow",
        return_value=datetime(2027, 1, 5, 12, tzinfo=UTC),
    ):
        sensor._handle_coordinator_update()
    assert sensor.available


def test_naive_instants_cannot_silently_use_the_servers_time_zone():
    with pytest.raises(ValueError, match="aware"):
        get_memorial_week(datetime(2027, 1, 5, 12), PARIS, 18)

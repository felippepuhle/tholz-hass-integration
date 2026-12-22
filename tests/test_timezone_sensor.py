"""Timezone header sensor is shown as a UTC offset."""

import pytest

from custom_components.tholz.entities.header.header_sensor import (
    HeaderSensor,
    format_utc_offset,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (-10800, "UTC-03:00"),
        (0, "UTC+00:00"),
        (19800, "UTC+05:30"),
        (-12600, "UTC-03:30"),
        (None, None),
        ("x", "x"),
        (True, True),
    ],
)
def test_format_utc_offset(raw, expected):
    assert format_utc_offset(raw) == expected


def test_timezone_sensor_state(hass, entry, manager):
    sensor = HeaderSensor(hass, entry, manager, {}, "timezone", {"timezone": -10800})
    sensor._state = -10800
    assert sensor.state == "UTC-03:00"


def test_error_sensor_still_uses_transform(hass, entry, manager):
    sensor = HeaderSensor(hass, entry, manager, {}, "error", {})
    sensor._state = 0
    assert sensor.state == "0: Sem erro ou aviso."

"""Basic SmartHeat: electric backup setpoint is writable via a number entity."""

import pytest

from custom_components.tholz.entities.heating.heating_setpoint_number import (
    get_heating_setpoint_numbers,
)


def _device(device_id, backup=None):
    return {
        "id": device_id,
        "heatings": {
            "h1": {"type": 3, "t1": 245, "t2": 251, "t3": 252, "sp": 700},
            "h2": backup or {"type": 5, "t1": 251, "sp": 450, "on": False, "opMode": 0},
        },
    }


def test_basic_smartheat_gets_backup_setpoint_number(hass, entry, manager):
    numbers = get_heating_setpoint_numbers(hass, entry, manager, _device(21534))
    assert len(numbers) == 1
    number = numbers[0]
    assert number.native_value == 45.0
    assert number.native_min_value == 0
    assert number.native_max_value == 99
    assert number.native_step == 1.0
    assert number.name.endswith(" Ajuste Temperatura Apoio Elétrico")


def test_reported_bounds_are_used(hass, entry, manager):
    backup = {"type": 5, "t1": 251, "sp": 450, "minSp": 300, "maxSp": 600}
    (number,) = get_heating_setpoint_numbers(
        hass, entry, manager, _device(21534, backup)
    )
    assert number.native_min_value == 30.0
    assert number.native_max_value == 60.0


@pytest.mark.parametrize("device_id", [21505, 21392, 21562])
def test_other_models_unchanged(hass, entry, manager, device_id):
    assert get_heating_setpoint_numbers(hass, entry, manager, _device(device_id)) == []


@pytest.mark.asyncio
async def test_set_value_sends_only_sp(hass, entry, manager, client):
    client.set_status.return_value = None
    (number,) = get_heating_setpoint_numbers(hass, entry, manager, _device(21534))
    await number.async_set_native_value(46)
    client.set_status.assert_called_once_with({"heatings": {"h2": {"sp": 460}}})

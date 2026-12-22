"""Basic SmartHeat: the inert solar switch is not created."""

import pytest

from custom_components.tholz.entities.heating.heating_switch import (
    get_heating_switches,
)


def _switch_names(hass, entry, manager, data):
    return sorted(s.name for s in get_heating_switches(hass, entry, manager, data))


def _device(device_id):
    return {
        "id": device_id,
        "heatings": {
            "h1": {"type": 3, "t1": 245, "t2": 251, "t3": 252, "sp": 700},
            "h2": {"type": 5, "t1": 251, "sp": 450, "on": False, "opMode": 0},
        },
    }


def test_basic_smartheat_has_no_solar_switch(hass, entry, manager):
    names = _switch_names(hass, entry, manager, _device(21534))
    assert not any(name.endswith(" Solar") for name in names)
    assert any(name.endswith(" Apoio Elétrico") for name in names)


@pytest.mark.parametrize("device_id", [21505, 21392, 21562])
def test_other_models_keep_solar_switch(hass, entry, manager, device_id):
    names = _switch_names(hass, entry, manager, _device(device_id))
    assert any(name.endswith(" Solar") for name in names)
    assert any(name.endswith(" Apoio Elétrico") for name in names)

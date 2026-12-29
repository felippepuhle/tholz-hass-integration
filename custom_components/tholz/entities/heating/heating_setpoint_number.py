from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTemperature

from ...utils.const import DOMAIN, CONF_NAME_KEY, ENTITIES_SCAN_INTERVAL
from ...utils.device import DEVICE_MODEL, get_device_info
from ...utils.dict import get_in, set_in
from .const import HEATING_TYPE
from .utils import get_heating_sensor_type, get_native_temperature, get_valid_heatings

# Models where the electric backup setpoint ("sp") is written over the socket.
# Only "sp" is sent; the other channel fields are read-only.
BACKUP_SETPOINT_NUMBER_MODELS = {DEVICE_MODEL.BASIC_SMART_HEAT}

# Fallback bounds (°C) when the device doesn't report minSp/maxSp.
DEFAULT_MIN_SP = 0
DEFAULT_MAX_SP = 99


def get_heating_setpoint_numbers(hass, entry, manager, data):
    if (
        not isinstance(data, dict)
        or data.get("id") not in BACKUP_SETPOINT_NUMBER_MODELS
    ):
        return []
    device_info = get_device_info(entry, data)
    return [
        HeatingSetpointNumber(hass, entry, manager, device_info, heating_key, state)
        for heating_key, state in get_valid_heatings(data)
        if get_heating_sensor_type(state) == HEATING_TYPE.APOIO_ELETRICO
    ]


class HeatingSetpointNumber(NumberEntity):
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_mode = NumberMode.BOX

    def __init__(self, hass, entry, manager, device_info, heating_key, state):
        self._hass = hass
        self._entry = entry
        self._manager = manager
        self._device_info = device_info
        self._heating_key = heating_key

        self._state = state

        self._attr_should_poll = True
        self._attr_scan_interval = ENTITIES_SCAN_INTERVAL

    async def async_update(self):
        data = await self._manager.get_status()
        if data:
            self._state = get_in(data, self._heating_key, self._state)

    async def async_set_native_value(self, value: float):
        data = await self._manager.set_status(
            set_in({}, self._heating_key, {"sp": round(value * 10)})
        )
        if data and isinstance(data, dict):
            self._state = get_in(data, self._heating_key, self._state)

    @property
    def native_value(self):
        return get_native_temperature(self._state.get("sp"))

    @property
    def native_min_value(self):
        value = get_native_temperature(self._state.get("minSp"))
        return DEFAULT_MIN_SP if value is None else value

    @property
    def native_max_value(self):
        value = get_native_temperature(self._state.get("maxSp"))
        return DEFAULT_MAX_SP if value is None else value

    @property
    def native_step(self):
        value = get_native_temperature(self._state.get("stepSp"))
        return 1.0 if value is None else value

    @property
    def name(self):
        return (
            f"{self._entry.data.get(CONF_NAME_KEY)} Ajuste Temperatura Apoio Elétrico"
        )

    @property
    def icon(self):
        return "mdi:thermometer-plus"

    @property
    def unique_id(self):
        return (
            f"{DOMAIN}_{self._entry.entry_id}_heating_{self._heating_key[-1]}_sp_number"
        )

    @property
    def device_info(self):
        return self._device_info

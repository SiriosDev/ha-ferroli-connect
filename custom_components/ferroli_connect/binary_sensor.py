"""Read-only boiler activity sensors."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN
from .device_info import (
    boiler_device_info,
    domestic_hot_water_device_info,
    heating_device_info,
)


async def async_setup_entry(hass, entry, async_add_entities):
    device = entry.data["device"]
    async_add_entities([
        FerroliActivitySensor(
            hass, entry, "heating_active", "heating_active", "heating_active",
            heating_device_info(hass, device)),
        FerroliActivitySensor(
            hass, entry, "burner_active", "burner_active", "burner_active",
            boiler_device_info(device)),
        FerroliActivitySensor(
            hass, entry, "dhw_active", "domestic_hot_water_active",
            None, domestic_hot_water_device_info(hass, device)),
        FerroliBoilerErrorSensor(hass, entry),
    ])


def _boiler_error_active(state):
    error_info = state.get("error_info_raw")
    device_error = state.get("device_error_raw")
    if (not isinstance(error_info, str) or not error_info.startswith("0x") or
            not isinstance(device_error, str) or not device_error.startswith("0x")):
        return None
    combined = error_info[2:] + device_error[2:]
    if not combined:
        return None
    return combined != "0000"


class FerroliActivitySensor(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_device_class = BinarySensorDeviceClass.HEAT

    def __init__(self, hass, entry, state_key, unique_suffix, translation_key, device_info):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.state_key = state_key
        self._attr_translation_key = translation_key
        if translation_key is None:
            self._attr_name = None
            self._attr_icon = "mdi:water-boiler"
        self._attr_unique_id = f"{entry.data['device'].get('slug')}_{unique_suffix}"
        self._attr_device_info = device_info
        self._attr_is_on = None
        self._attr_available = False

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update))
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        valid = state.get(self.state_key)
        self._attr_available = isinstance(valid, bool)
        self._attr_is_on = valid if isinstance(valid, bool) else None
        self.async_write_ha_state()


class FerroliBoilerErrorSensor(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_name = None

    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        device = entry.data["device"]
        self._attr_unique_id = f"{device.get('slug')}_boiler_error"
        self._attr_device_info = boiler_device_info(device)
        self._attr_is_on = None
        self._attr_available = False

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update))
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        error_active = _boiler_error_active(state)
        self._attr_available = error_active is not None
        self._attr_is_on = error_active
        self.async_write_ha_state()

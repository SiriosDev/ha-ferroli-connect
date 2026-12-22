"""Opt-in boiler water setpoint controls with telemetry-confirmed writes."""

import time

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import UnitOfTemperature
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import EntityCategory

from . import codec
from .const import (
    CONFIRM_BOILER_SETPOINTS,
    CONFIRM_WEEKLY_SCHEDULE,
    DOMAIN,
    get_entry_option,
)
from .device_info import (
    domestic_hot_water_device_info,
    heating_device_info,
    secondary_device_info,
    secondary_devices,
)

NUMBERS = (
    (
        "heating_water_target_temperature",
        "heating_water_target",
        "heating_water_target",
        25,
        85,
        False,
    ),
    (
        "dhw_target_temperature",
        "domestic_hot_water_target",
        "domestic_hot_water_target",
        30,
        65,
        True,
    ),
)

PROGRAM_TEMPERATURES = (
    (0, "program_temperature_t1"),
    (1, "program_temperature_t2"),
    (2, "program_temperature_t3"),
)


async def async_setup_entry(hass, entry, async_add_entities):
    entities = []
    if get_entry_option(entry, CONFIRM_BOILER_SETPOINTS):
        entities.extend(
            FerroliWaterTargetNumber(hass, entry, *description)
            for description in NUMBERS
        )
    if get_entry_option(entry, CONFIRM_WEEKLY_SCHEDULE):
        for child in secondary_devices(entry.data["device"]):
            entities.extend(
                FerroliProgramTemperatureNumber(hass, entry, child, band, key)
                for band, key in PROGRAM_TEMPERATURES
            )
    if entities:
        async_add_entities(entities)


class FerroliWaterTargetNumber(NumberEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(
        self,
        hass,
        entry,
        state_key,
        unique_suffix,
        translation_key,
        minimum,
        maximum,
        dhw,
    ):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.state_key = state_key
        self._attr_translation_key = translation_key
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_value = None
        self._attr_available = False
        device = entry.data["device"]
        self._attr_unique_id = f"{device.get('slug')}_{unique_suffix}"
        if dhw:
            self.flag = 0x2003
            self._attr_device_info = domestic_hot_water_device_info(hass, device)
        else:
            self.flag = 0x200B
            self._attr_device_info = heating_device_info(hass, device)

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update
            )
        )
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        value = state.get(self.state_key)
        self._attr_available = isinstance(value, (int, float)) and not isinstance(
            value, bool
        )
        self._attr_native_value = value if self._attr_available else None
        self.async_write_ha_state()

    async def async_set_native_value(self, value):
        if not get_entry_option(self.entry, CONFIRM_BOILER_SETPOINTS):
            raise RuntimeError(
                "Enable boiler setpoint controls during setup or in integration options"
            )
        current = self.runtime.state.get(self.state_key)
        if current is None:
            raise RuntimeError("A current boiler setpoint telemetry value is required")
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not float(value).is_integer()
        ):
            raise ValueError("Boiler setpoint must be an integer Celsius value")
        value = int(value)
        if not self._attr_native_min_value <= value <= self._attr_native_max_value:
            raise ValueError("Boiler setpoint is outside the supported range")
        packet = (
            codec.dhw_target_command if self.flag == 0x2003 else codec.target_command
        )(
            value,
            msg_id=self.runtime.next_message_id(),
            timezone_offset_hours=max(0, min(255, 12 - int(time.timezone / 3600))),
        )
        await self.runtime.control_boiler_setpoint(
            packet, state_key=self.state_key, expected_value=float(value)
        )


class FerroliProgramTemperatureNumber(NumberEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = 5
    _attr_native_max_value = 35
    _attr_native_step = 0.5
    _attr_mode = NumberMode.BOX

    def __init__(self, hass, entry, child, band, translation_key):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.child_sdid = child["sdid"]
        self.band = band
        self._attr_translation_key = translation_key
        self._attr_unique_id = (
            f"{entry.data['device'].get('slug')}_{self.child_sdid}_"
            f"program_temperature_t{band + 1}"
        )
        self._attr_device_info = secondary_device_info(
            hass, entry.data["device"], child
        )
        registered_device = next(
            (
                device
                for device in dr.async_get(hass).devices
                if device.identifiers == self._attr_device_info["identifiers"]
            ),
            None,
        )
        self.thermostat_device_id = (
            registered_device.id if registered_device is not None else None
        )
        self._attr_native_value = None
        self._attr_available = True
        self._attr_extra_state_attributes = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update
            )
        )
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        schedules = state.get("thermostat_schedules", {})
        schedule = schedules.get(self.child_sdid, {})
        temperatures = schedule.get("temperatures")
        value = (
            temperatures[self.band]
            if isinstance(temperatures, (list, tuple)) and len(temperatures) == 3
            else None
        )
        self._attr_available = True
        self._attr_native_value = (
            value
            if isinstance(value, (int, float)) and not isinstance(value, bool)
            else None
        )
        sources = schedule.get("temperature_sources")
        source = (
            sources[self.band]
            if isinstance(sources, (list, tuple)) and len(sources) == 3
            else None
        )
        attributes = {"program_temperature_band": self.band + 1}
        if self.thermostat_device_id is not None:
            attributes["thermostat_device_id"] = self.thermostat_device_id
        if source == "sent_unconfirmed":
            attributes["write_status"] = "sent"
        elif source == "device_readback":
            attributes["value_source"] = "device_readback"
        self._attr_extra_state_attributes = attributes
        self.async_write_ha_state()

    async def async_set_native_value(self, value):
        if not get_entry_option(self.entry, CONFIRM_WEEKLY_SCHEDULE):
            raise RuntimeError(
                "Enable schedule sending during setup or in integration options"
            )
        await self.runtime.send_thermostat_program_temperature(
            self.child_sdid, self.band, value
        )

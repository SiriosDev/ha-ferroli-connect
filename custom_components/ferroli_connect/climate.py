"""Room thermostat control, separate from boiler water and relay controls."""

import time

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .codec import (
    THERMOSTAT_MODE_MANUAL,
    THERMOSTAT_MODE_OFF,
    THERMOSTAT_MODE_PROGRAMMING,
    THERMOSTAT_MODE_VACATION,
    thermostat_manual_temperature_flag,
    thermostat_mode_command,
    thermostat_override_state_command,
    thermostat_override_temperature_command,
    thermostat_temperature_command,
)
from .const import CONFIRM_CONTROL, DOMAIN, get_entry_option
from .device_info import secondary_device_info, secondary_devices

PRESET_TO_MODE = {
    "heat": THERMOSTAT_MODE_MANUAL,
    "vacation": THERMOSTAT_MODE_VACATION,
    "programming": THERMOSTAT_MODE_PROGRAMMING,
}
MODE_TO_PRESET = {mode: preset for preset, mode in PRESET_TO_MODE.items()}
ACTIVE_MODES = (
    THERMOSTAT_MODE_PROGRAMMING,
    THERMOSTAT_MODE_MANUAL,
    THERMOSTAT_MODE_VACATION,
)


async def async_setup_entry(hass, entry, async_add_entities):
    children = secondary_devices(entry.data["device"])
    async_add_entities(
        [FerroliHeating(hass, entry, child, len(children)) for child in children]
    )


class FerroliHeating(ClimateEntity):
    _attr_has_entity_name = True
    _attr_name = None
    _attr_entity_category = None
    _attr_translation_key = "room_thermostat"
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT]
    _attr_preset_modes = ["heat", "programming", "vacation"]
    _attr_supported_features = ClimateEntityFeature(0)
    _attr_available = False

    def __init__(self, hass, entry, child, child_count):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self._state = {}
        self._attr_hvac_mode = None
        self._attr_supported_features = ClimateEntityFeature(0)
        if get_entry_option(entry, CONFIRM_CONTROL):
            self._attr_supported_features = (
                ClimateEntityFeature.TARGET_TEMPERATURE
                | ClimateEntityFeature.PRESET_MODE
            )
        device = entry.data["device"]
        self.sdid = child["sdid"]
        self.manual_temp_flag = thermostat_manual_temperature_flag(device, child)
        self._attr_unique_id = (
            f"{device.get('slug')}_heating"
            if child_count == 1
            else f"{device.get('slug')}_{self.sdid}_heating"
        )
        self._attr_device_info = secondary_device_info(hass, device, child)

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
        thermostats = state.get("thermostats")
        if isinstance(thermostats, dict):
            room_state = thermostats.get(self.sdid, {})
        else:
            room_state = state
        self._state = dict(room_state) if isinstance(room_state, dict) else {}
        mode = self._state.get("room_mode")
        self._attr_available = "room_temperature" in self._state
        self._attr_native_current_temperature = self._state.get("room_temperature")
        if mode in (THERMOSTAT_MODE_MANUAL, THERMOSTAT_MODE_OFF):
            self._attr_native_target_temperature = self._state.get(
                "room_manual_target_temperature"
            )
        elif mode == THERMOSTAT_MODE_PROGRAMMING:
            if self._state.get("room_override_active") is True:
                self._attr_native_target_temperature = self._state.get(
                    "room_override_target_temperature"
                )
            else:
                self._attr_native_target_temperature = self._state.get(
                    "room_base_target_temperature"
                )
        else:
            self._attr_native_target_temperature = None
        self._attr_extra_state_attributes = {
            "effective_room_target_temperature": self._attr_native_target_temperature,
            "overridden_room_target_temperature": self._state.get(
                "room_override_target_temperature"
            ),
        }
        self._attr_hvac_mode = (
            HVACMode.OFF
            if mode == THERMOSTAT_MODE_OFF
            else HVACMode.HEAT
            if mode in ACTIVE_MODES
            else None
        )
        self._attr_preset_mode = MODE_TO_PRESET.get(mode)
        self.async_write_ha_state()

    def _header(self):
        return {
            "msg_id": self.runtime.next_message_id(),
            "timezone_offset_hours": max(0, min(255, 12 - int(time.timezone / 3600))),
        }

    async def _control_allowed(self):
        if not get_entry_option(self.entry, CONFIRM_CONTROL):
            raise RuntimeError(
                "Enable thermostat control during setup or in integration options"
            )
        if self.sdid is None:
            raise RuntimeError("A thermostat child device is required")

    async def async_set_temperature(self, **kwargs):
        await self._control_allowed()
        mode = self._state.get("room_mode")
        before_payload = None
        expected_override_active = None
        if mode == THERMOSTAT_MODE_PROGRAMMING:
            expected_temperature_key = "room_override_target_temperature"
            expected_override_active = True
            if self._state.get("room_override_active") is not True:
                before_payload = thermostat_override_state_command(
                    self.sdid, True, **self._header()
                )
        elif mode in (THERMOSTAT_MODE_MANUAL, THERMOSTAT_MODE_OFF):
            if self._state.get("room_manual_target_temperature") is None:
                raise RuntimeError(
                    "A valid saved manual target is required before changing temperature"
                )
            expected_temperature_key = "room_manual_target_temperature"
        else:
            raise RuntimeError(
                "Temperature changes require known OFF, manual, or schedule mode"
            )
        value = kwargs.get("temperature")
        if mode == THERMOSTAT_MODE_PROGRAMMING:
            packet = thermostat_override_temperature_command(
                self.sdid, value, **self._header()
            )
        else:
            packet = thermostat_temperature_command(
                self.sdid,
                value,
                manual_temp_flag=self.manual_temp_flag,
                **self._header(),
            )
        await self.runtime.control_thermostat(
            packet,
            sdid=self.sdid,
            expected_mode=mode,
            expected_temperature=float(value),
            expected_temperature_key=expected_temperature_key,
            before_payload=before_payload,
            expected_override_active=expected_override_active,
        )

    async def async_set_hvac_mode(self, hvac_mode):
        await self._control_allowed()
        mode = self._state.get("room_mode")
        if hvac_mode == HVACMode.HEAT:
            if mode in ACTIVE_MODES:
                return
            if self._state.get("room_manual_target_temperature") is None:
                raise RuntimeError("Heat requires a saved manual target temperature")
            wire_mode = THERMOSTAT_MODE_MANUAL
        elif hvac_mode == HVACMode.OFF:
            if mode == THERMOSTAT_MODE_OFF:
                return
            wire_mode = THERMOSTAT_MODE_OFF
        else:
            raise ValueError("Only HEAT and OFF HVAC modes are supported")
        await self._set_mode(wire_mode)

    async def async_set_preset_mode(self, preset_mode):
        await self._control_allowed()
        if preset_mode not in PRESET_TO_MODE:
            raise ValueError(f"Unsupported thermostat preset: {preset_mode}")
        if (
            preset_mode == "heat"
            and self._state.get("room_manual_target_temperature") is None
        ):
            raise RuntimeError("Manual heat requires a saved target temperature")
        await self._set_mode(PRESET_TO_MODE[preset_mode])

    async def _set_mode(self, mode):
        await self.runtime.control_thermostat(
            thermostat_mode_command(self.sdid, mode, **self._header()),
            sdid=self.sdid,
            expected_mode=mode,
        )

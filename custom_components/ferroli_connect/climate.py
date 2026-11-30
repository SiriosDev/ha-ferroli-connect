"""Room thermostat control, separate from boiler water and relay controls."""
import time

from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACMode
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
    thermostat_temperature_command,
)
from .const import DOMAIN

PRESET_TO_MODE = {
    "heat": THERMOSTAT_MODE_MANUAL,
    "vacation": THERMOSTAT_MODE_VACATION,
    "programming": THERMOSTAT_MODE_PROGRAMMING,
}
MODE_TO_PRESET = {mode: preset for preset, mode in PRESET_TO_MODE.items()}
ACTIVE_MODES = (
    THERMOSTAT_MODE_MANUAL,
    THERMOSTAT_MODE_PROGRAMMING,
    THERMOSTAT_MODE_VACATION,
)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([FerroliHeating(hass, entry)])


class FerroliHeating(ClimateEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "room_thermostat"
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT]
    _attr_preset_modes = list(PRESET_TO_MODE)
    _attr_supported_features = ClimateEntityFeature(0)
    _attr_available = False

    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self._state = {}
        self._attr_hvac_mode = None
        self._attr_supported_features = ClimateEntityFeature(0)
        if entry.options.get("confirm_control", False):
            self._attr_supported_features = (
                ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.PRESET_MODE)
        device = entry.data["device"]
        children = device.get("child_devices", [])
        self.sdid = children[0].get("sdid") if len(children) == 1 and isinstance(children[0], dict) else None
        self.manual_temp_flag = thermostat_manual_temperature_flag(device)
        self._attr_unique_id = str(device.get("slug")) + "_heating"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, str(device.get("slug")))},
            "translation_key": "heating",
            "manufacturer": "Ferroli",
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update))
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        self._state = dict(state)
        mode = state.get("room_mode")
        self._attr_available = "room_temperature" in state
        self._attr_current_temperature = state.get("room_temperature")
        if mode in (THERMOSTAT_MODE_MANUAL, THERMOSTAT_MODE_OFF):
            self._attr_target_temperature = state.get("room_manual_target_temperature")
        else:
            self._attr_target_temperature = None
        self._attr_hvac_mode = (
            HVACMode.OFF if mode == THERMOSTAT_MODE_OFF
            else HVACMode.HEAT if mode in ACTIVE_MODES else None)
        self._attr_preset_mode = MODE_TO_PRESET.get(mode)
        self.async_write_ha_state()

    def _header(self):
        return {"msg_id": self.runtime.next_message_id(),
                "timezone_offset_hours": max(0, min(255, 12 - int(time.timezone / 3600)))}

    async def _control_allowed(self):
        if not self.entry.options.get("confirm_control", False):
            raise RuntimeError("Enable thermostat control in integration options first")
        if self.sdid is None:
            raise RuntimeError("A single thermostat child device is required")

    async def async_set_temperature(self, **kwargs):
        await self._control_allowed()
        if self._state.get("room_mode") not in (THERMOSTAT_MODE_MANUAL, THERMOSTAT_MODE_OFF):
            raise RuntimeError("Temperature changes require known OFF or manual mode")
        if self._state.get("room_manual_target_temperature") is None:
            raise RuntimeError("A valid saved manual target is required before changing temperature")
        value = kwargs.get("temperature")
        await self.runtime.control_thermostat(
            thermostat_temperature_command(
                self.sdid, value, manual_temp_flag=self.manual_temp_flag, **self._header()),
            expected_mode=self._state["room_mode"], expected_temperature=float(value))

    async def async_set_hvac_mode(self, hvac_mode):
        await self._control_allowed()
        mode = self._state.get("room_mode")
        if hvac_mode == HVACMode.HEAT:
            if mode in ACTIVE_MODES:
                return
            if mode != THERMOSTAT_MODE_OFF:
                raise RuntimeError("Heat requires a known OFF or active thermostat mode")
            if self._state.get("room_manual_target_temperature") is None:
                raise RuntimeError("Manual heat requires a saved target temperature")
            wire_mode = THERMOSTAT_MODE_MANUAL
        elif hvac_mode == HVACMode.OFF:
            if mode == THERMOSTAT_MODE_OFF:
                return
            if mode not in ACTIVE_MODES:
                raise RuntimeError("OFF requires a known active thermostat mode")
            wire_mode = THERMOSTAT_MODE_OFF
        else:
            raise ValueError("Only HEAT and OFF HVAC modes are supported")
        await self._set_mode(wire_mode)

    async def async_set_preset_mode(self, preset_mode):
        await self._control_allowed()
        if preset_mode not in PRESET_TO_MODE:
            raise ValueError(f"Unsupported thermostat preset: {preset_mode}")
        if self._state.get("room_mode") not in (*ACTIVE_MODES, THERMOSTAT_MODE_OFF):
            raise RuntimeError("Preset changes require a known OFF or active thermostat mode")
        if (preset_mode == "heat" and
                self._state.get("room_manual_target_temperature") is None):
            raise RuntimeError("Manual heat requires a saved target temperature")
        await self._set_mode(PRESET_TO_MODE[preset_mode])

    async def _set_mode(self, mode):
        await self.runtime.control_thermostat(
            thermostat_mode_command(self.sdid, mode, **self._header()),
            expected_mode=mode,
        )

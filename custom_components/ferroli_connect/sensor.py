"""Read-only boiler water temperature sensors."""
import json
from pathlib import Path

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import EntityCategory

from .const import DOMAIN
from .device_info import (
    boiler_device_info,
    domestic_hot_water_device_info,
    heating_device_info,
)

with Path(__file__).with_name("error_codes.json").open(encoding="utf-8") as file:
    ERROR_CODES = json.load(file)


SENSORS = (
    ("current_temperature", "heating_water_temperature", "heating_water_temperature"),
    ("dhw_current_temperature", "domestic_hot_water_temperature", "domestic_hot_water_temperature"),
    ("room_temperature", "room_temperature", "room_temperature"),
    ("heating_modulation", "heating_modulation", "heating_modulation"),
)

RAW_DIAGNOSTIC_SENSORS = (
    ("device_error_raw", "device_error_raw", "device_error_raw"),
    ("error_info_raw", "error_info_raw", "error_info_raw"),
    ("combined_error_code", "combined_error_code", "combined_error_code"),
    ("raw_tlv_fields", "raw_tlv_fields", "raw_tlv_fields"),
)

DEVICE_METADATA_FIELDS = (
    "name", "type", "device_type", "product_code", "device_code",
    "model", "model_name", "device_model", "modelName", "modelNo",
    "serial", "serial_number", "serial_no", "serialNumber", "serialNo", "sn",
    "firmware_version", "firmwareVersion", "software_version", "sw_version",
    "hardware_version", "hardwareVersion", "hw_version",
)
CHILD_METADATA_FIELDS = (
    "sdid", "version", "model", "model_name", "device_model", "modelName", "modelNo",
    "serial", "serial_number", "serial_no", "serialNumber", "serialNo", "sn",
    "firmware_version", "firmwareVersion", "software_version", "sw_version",
    "hardware_version", "hardwareVersion", "hw_version",
)


def _device_metadata_attributes(device):
    attributes = {"api_field_names": sorted(str(key) for key in device)}
    for key in DEVICE_METADATA_FIELDS:
        value = device.get(key)
        if value is not None and isinstance(value, (str, int, float, bool)):
            attributes[key] = value
    children = device.get("child_devices")
    if isinstance(children, list):
        for index, child in enumerate(children):
            if not isinstance(child, dict):
                continue
            prefix = f"child_devices.{index}."
            attributes[f"{prefix}api_field_names"] = sorted(str(key) for key in child)
            for key in CHILD_METADATA_FIELDS:
                value = child.get(key)
                if value is not None and isinstance(value, (str, int, float, bool)):
                    attributes[f"{prefix}{key}"] = value
    return attributes


def _combined_error_code(state):
    error_info = state.get("error_info_raw")
    device_error = state.get("device_error_raw")
    if (not isinstance(error_info, str) or not error_info.startswith("0x") or
            not isinstance(device_error, str) or not device_error.startswith("0x")):
        return None
    combined = error_info[2:] + device_error[2:]
    if not combined:
        return None
    return combined[1:] if combined.startswith("0") else combined


def _combined_error_attributes(error_code, language):
    locale = (language or "en").split("-", maxsplit=1)[0].lower()
    locale = {"ell": "el", "pol": "pl"}.get(locale, locale)
    localized_catalogue = ERROR_CODES.get(locale, ERROR_CODES["en"])
    details = localized_catalogue["codes"].get(error_code.upper())
    if details is None:
        return None
    definitions = localized_catalogue["definitions"]
    return {
        "anomaly": details["anomaly"],
        "causes": [
            {
                definitions["cause"]: cause["cause"],
                definitions["solution"]: cause["solutions"],
            }
            for cause in details["causes"]
        ],
        "extra_1": details["extras"][0],
        "extra_2": details["extras"][1],
        "extra_3": details["extras"][2],
    }


async def async_setup_entry(hass, entry, async_add_entities):
    entities = [FerroliWaterSensor(hass, entry, *description)
                for description in SENSORS
                if description[0] != "room_override_active"]
    entities.extend(FerroliRawDiagnosticSensor(hass, entry, *description)
                    for description in RAW_DIAGNOSTIC_SENSORS)
    entities.append(FerroliDeviceMetadataSensor(hass, entry))
    async_add_entities(entities)


class FerroliWaterSensor(SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_has_entity_name = True

    def __init__(self, hass, entry, state_key, unique_suffix, translation_key):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.state_key = state_key
        self._attr_translation_key = translation_key
        if state_key == "room_temperature":
            self._attr_entity_category = None
        elif state_key == "heating_modulation":
            self._attr_native_unit_of_measurement = PERCENTAGE
            self._attr_device_class = None
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif state_key in ("current_temperature", "dhw_current_temperature", "room_temperature"):
            self._attr_state_class = SensorStateClass.MEASUREMENT
        device = entry.data["device"]
        self._attr_unique_id = f"{device.get('slug')}_{unique_suffix}"
        if state_key.startswith("dhw_"):
            self._attr_device_info = domestic_hot_water_device_info(hass, device)
        elif state_key == "heating_modulation":
            self._attr_device_info = boiler_device_info(device)
        else:
            self._attr_device_info = heating_device_info(hass, device)
        self._attr_native_value = None
        self._attr_available = False

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update))
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        value = state.get(self.state_key)
        self._attr_available = isinstance(value, (int, float)) and not isinstance(value, bool)
        self._attr_native_value = value if self._attr_available else None
        self.async_write_ha_state()


class FerroliRawDiagnosticSensor(SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = None
    _attr_native_unit_of_measurement = None
    _attr_has_entity_name = True

    def __init__(self, hass, entry, state_key, unique_suffix, translation_key):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.state_key = state_key
        self._attr_translation_key = translation_key
        device = entry.data["device"]
        self._attr_unique_id = f"{device.get('slug')}_{unique_suffix}"
        self._attr_device_info = boiler_device_info(device)
        self._attr_native_value = None
        self._attr_extra_state_attributes = None
        self._attr_available = False

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update))
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        if self.state_key == "combined_error_code":
            value = _combined_error_code(state)
            self._attr_available = value is not None
            self._attr_native_value = value
            self._attr_extra_state_attributes = (
                _combined_error_attributes(value, self.hass.config.language)
                if value is not None else None
            )
        elif self.state_key == "raw_tlv_fields":
            value = state.get(self.state_key)
            fields = value if isinstance(value, dict) and value else None
            self._attr_available = fields is not None
            self._attr_native_value = len(fields) if fields is not None else None
            self._attr_extra_state_attributes = fields
        else:
            value = state.get(self.state_key)
            self._attr_available = isinstance(value, str)
            self._attr_native_value = value if self._attr_available else None
        self.async_write_ha_state()


class FerroliDeviceMetadataSensor(SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = None
    _attr_native_unit_of_measurement = None
    _attr_has_entity_name = True
    _attr_translation_key = "device_metadata_raw"

    def __init__(self, hass, entry):
        device = entry.data["device"]
        value = device.get("type")
        if value is None:
            value = device.get("name")
        self._attr_native_value = str(value) if value is not None else None
        self._attr_available = value is not None
        self._attr_extra_state_attributes = _device_metadata_attributes(device)
        self._attr_unique_id = f"{device.get('slug')}_device_metadata_raw"
        self._attr_device_info = boiler_device_info(device)

"""Read-only boiler water temperature sensors."""

import json
import math
from pathlib import Path

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    UnitOfPressure,
    UnitOfTemperature,
)
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .codec import (
    parse_boiler_error,
    thermostat_program_active_slot_at,
    thermostat_program_temperature_at,
)
from .const import (
    CONF_ERROR_CODE_MODEL,
    CONFIRM_WEEKLY_SCHEDULE,
    DEFAULT_ERROR_CODE_MODEL,
    DOMAIN,
    ERROR_CODE_MODEL_NONE,
    ERROR_CODE_MODELS,
    get_entry_option,
)
from .device_info import (
    boiler_device_info,
    domestic_hot_water_device_info,
    gateway_device_info,
    heating_device_info,
    normalize_mac_address,
    secondary_device_identifier,
    secondary_device_info,
    secondary_devices,
)
from .repairs import update_boiler_error_repair

ERROR_CODE_ATTRIBUTION = {
    "en": "The accuracy of this information is not guaranteed; always consult the boiler's official manual.",
    "es": "La precisión de esta información no está garantizada; consulta siempre el manual oficial de la caldera.",
    "it": "L'accuratezza di queste informazioni non è garantita; consulta sempre il manuale ufficiale della caldaia.",
    "fr": "L'exactitude de ces informations n'est pas garantie; consultez toujours le manuel officiel de la chaudière.",
    "el": "Η ακρίβεια αυτών των πληροφοριών δεν είναι εγγυημένη· να συμβουλεύεστε πάντα το επίσημο εγχειρίδιο του λέβητα.",
    "pl": "Dokładność tych informacji nie jest zagwarantowana; zawsze korzystaj z oficjalnej instrukcji kotła.",
    "ro": "Exactitatea acestor informații nu este garantată; consultați întotdeauna manualul oficial al centralei.",
}


SENSORS = (
    ("current_temperature", "heating_water_temperature", "heating_water_temperature"),
    (
        "dhw_current_temperature",
        "domestic_hot_water_temperature",
        "domestic_hot_water_temperature",
    ),
    ("room_temperature", "room_temperature", "room_temperature"),
    ("water_pressure", "water_pressure", "water_pressure"),
    ("heating_modulation", "heating_modulation", "heating_modulation"),
)

RAW_DIAGNOSTIC_SENSORS = (
    ("device_error_raw", "device_error_raw", "device_error_raw"),
    ("error_info_raw", "error_info_raw", "error_info_raw"),
    ("combined_error_code", "combined_error_code", "combined_error_code"),
)

WINTER_SUMMER_MODE_STATES = {
    0: "summer",
    1: "winter",
    2: "off",
}


GATEWAY_METADATA_SENSORS = (
    ("slug", "gateway_slug"),
    ("owner_slug", "gateway_owner_slug"),
    ("wifiSignal", "gateway_wifi_signal"),
    ("extra_info", "gateway_extra_info"),
)
GATEWAY_VERSION_SENSORS = (
    ("mcu_hardware", "gateway_mcu_hardware"),
    ("mcu_protocol", "gateway_mcu_protocol"),
    ("mcu_software", "gateway_mcu_software"),
    ("wifi_hardware", "gateway_wifi_hardware"),
    ("wifi_software", "gateway_wifi_software"),
)
CHILD_METADATA_SENSORS = (
    ("sdid", "child_device_sdid"),
    ("slug", "child_device_slug"),
)
BOILER_INFO_SENSORS = (
    ("installation_date", "boiler_installation_date"),
    ("wifi_box_slug", "boiler_wifi_box_slug"),
    ("owner_slug", "boiler_owner_slug"),
    ("slug", "boiler_slug"),
    ("create_time", "boiler_create_time"),
)
DISABLED_BY_DEFAULT_METADATA_SENSORS = frozenset(
    {
        "gateway_wifi_signal",
        "gateway_mcu_hardware",
        "gateway_mcu_protocol",
        "gateway_mcu_software",
        "gateway_wifi_hardware",
        "gateway_wifi_software",
        "gateway_extra_info",
        "gateway_slug",
        "gateway_owner_slug",
        "boiler_owner_slug",
        "boiler_slug",
        "boiler_wifi_box_slug",
        "boiler_installation_date",
        "boiler_create_time",
        "child_device_sdid",
        "child_device_slug",
    }
)
PROGRAM_DAYS = (
    "sunday",
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
)


def _metadata_sensor_value(source, field):
    value = source.get(field)
    if field == "mac_address":
        return normalize_mac_address(value)
    if field == "wifiSignal":
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return (
                value if not isinstance(value, float) or math.isfinite(value) else None
            )
        if isinstance(value, str):
            try:
                value = float(value.strip())
            except ValueError:
                return None
            return value if math.isfinite(value) else None
        return None
    if field == "extra_info":
        if not isinstance(value, dict):
            return None
        value = ", ".join(sorted(str(key) for key in value))
        return value or None
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    if isinstance(value, (str, int, float)):
        return value
    return None


def _boiler_error_code(state):
    error = parse_boiler_error(
        state.get("device_error_raw"), state.get("error_info_raw")
    )
    return error["display"] if error else None


def _remove_obsolete_winter_summer_sensor(hass, entry):
    device = entry.data.get("device")
    slug = device.get("slug") if isinstance(device, dict) else None
    if not isinstance(slug, str) or not slug:
        return
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{slug}_winter_summer_mode"
    )
    if entity_id is None:
        return
    registry_entry = registry.entities.get(entity_id)
    if registry_entry is not None and registry_entry.config_entry_id == entry.entry_id:
        registry.async_remove(entity_id)


def _has_winter_summer_mode(state):
    value = state.get("winter_summer_mode")
    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value in WINTER_SUMMER_MODE_STATES
    )


def _setup_winter_summer_mode_sensor(hass, entry, async_add_entities):
    runtime = hass.data[DOMAIN][entry.entry_id]
    entity = FerroliWaterSensor(
        hass,
        entry,
        "winter_summer_mode",
        "winter_summer_mode",
        "winter_summer_mode",
    )
    if _has_winter_summer_mode(runtime.state):
        async_add_entities([entity])
        return

    added = False
    listener_active = True

    def add_when_available(state):
        nonlocal added
        if added or not _has_winter_summer_mode(state):
            return
        added = True
        async_add_entities([entity])
        remove_listener()

    disconnect = async_dispatcher_connect(
        hass, f"{DOMAIN}_{entry.entry_id}_update", add_when_available
    )

    def remove_listener():
        nonlocal listener_active
        if listener_active:
            listener_active = False
            disconnect()

    entry.async_on_unload(remove_listener)


def _localized_error_code_attribution(language):
    locale = (language or "en").split("-", maxsplit=1)[0].lower()
    locale = {"ell": "el", "pol": "pl"}.get(locale, locale)
    return ERROR_CODE_ATTRIBUTION.get(locale, ERROR_CODE_ATTRIBUTION["en"])


def _load_error_code_catalogue(model):
    if model not in ERROR_CODE_MODELS:
        raise ValueError(f"Unsupported error-code model: {model}")
    path = Path(__file__).parent / "error_codes" / f"{model}.json"
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def _boiler_error_attributes(error_code, language, error_codes):
    if error_codes is None:
        return None
    locale = (language or "en").split("-", maxsplit=1)[0].lower()
    locale = {"ell": "el", "pol": "pl"}.get(locale, locale)
    locales = [locale, "en"]
    locales.extend(key for key in error_codes if key not in locales)
    error_code = error_code.upper()
    localized_catalogue = next(
        (
            error_codes[key]
            for key in locales
            if key in error_codes and error_code in error_codes[key].get("codes", {})
        ),
        None,
    )
    if localized_catalogue is None:
        return None
    definitions = localized_catalogue.get("definitions", {})
    details = localized_catalogue["codes"][error_code]
    return {
        "anomaly": details.get("anomaly"),
        "causes": [
            {
                definitions.get("cause", "Cause"): cause.get("cause"),
                definitions.get("solution", "Solution"): cause.get("solutions", []),
            }
            for cause in details.get("causes", [])
        ],
        "extras": localized_catalogue.get("extras", []),
    }


async def async_setup_entry(hass, entry, async_add_entities):
    error_code_model = get_entry_option(
        entry, CONF_ERROR_CODE_MODEL, DEFAULT_ERROR_CODE_MODEL
    )
    if error_code_model == ERROR_CODE_MODEL_NONE:
        error_codes = None
    else:
        error_codes = await hass.async_add_executor_job(
            _load_error_code_catalogue, error_code_model
        )
    device = entry.data["device"]
    runtime = hass.data[DOMAIN][entry.entry_id]
    if not _has_winter_summer_mode(runtime.state):
        _remove_obsolete_winter_summer_sensor(hass, entry)
    _setup_winter_summer_mode_sensor(hass, entry, async_add_entities)
    children = secondary_devices(device)
    entities = [
        FerroliWaterSensor(hass, entry, *description)
        for description in SENSORS
        if description[0] != "room_temperature"
    ]
    if get_entry_option(entry, CONFIRM_WEEKLY_SCHEDULE):
        entities.extend(
            FerroliProgramTemperatureSensor(hass, entry, child) for child in children
        )
    entities.extend(
        FerroliWaterSensor(
            hass,
            entry,
            "room_temperature",
            "room_temperature"
            if len(children) == 1
            else f"room_temperature_{child['sdid']}",
            "room_temperature",
            child["sdid"],
        )
        for child in children
    )
    entities.extend(
        FerroliRawDiagnosticSensor(
            hass, entry, *description, error_codes, error_codes is not None
        )
        for description in RAW_DIAGNOSTIC_SENSORS
    )
    entities.extend(
        FerroliMetadataSensor(hass, entry, "gateway", field, translation_key, device)
        for field, translation_key in GATEWAY_METADATA_SENSORS
        if field == "wifiSignal" or _metadata_sensor_value(device, field) is not None
    )
    gateway_version = device.get("version")
    if isinstance(gateway_version, dict):
        entities.extend(
            FerroliMetadataSensor(
                hass,
                entry,
                "gateway_version",
                field,
                translation_key,
                gateway_version,
            )
            for field, translation_key in GATEWAY_VERSION_SENSORS
            if _metadata_sensor_value(gateway_version, field) is not None
        )
    raw_children = device.get("child_devices")
    if isinstance(raw_children, list):
        for index, child in enumerate(raw_children):
            if not isinstance(child, dict):
                continue
            entities.extend(
                FerroliMetadataSensor(
                    hass, entry, f"child_{index}", field, translation_key, child
                )
                for field, translation_key in CHILD_METADATA_SENSORS
                if (
                    secondary_device_identifier(child) is not None
                    and _metadata_sensor_value(child, field) is not None
                )
            )
    entities.extend(
        FerroliMetadataSensor(hass, entry, "boiler_info", field, translation_key, None)
        for field, translation_key in BOILER_INFO_SENSORS
    )
    async_add_entities(entities)


class FerroliWaterSensor(SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_has_entity_name = True

    def __init__(
        self, hass, entry, state_key, unique_suffix, translation_key, child_sdid=None
    ):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.state_key = state_key
        self.child_sdid = child_sdid
        self._attr_translation_key = translation_key
        if state_key == "room_temperature":
            self._attr_entity_category = None
        elif state_key == "water_pressure":
            self._attr_native_unit_of_measurement = UnitOfPressure.BAR
            self._attr_device_class = SensorDeviceClass.PRESSURE
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_entity_registry_enabled_default = False
        elif state_key == "winter_summer_mode":
            self._attr_native_unit_of_measurement = None
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = list(WINTER_SUMMER_MODE_STATES.values())
        elif state_key == "heating_modulation":
            self._attr_native_unit_of_measurement = PERCENTAGE
            self._attr_device_class = None
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif state_key in (
            "current_temperature",
            "dhw_current_temperature",
            "room_temperature",
        ):
            self._attr_state_class = SensorStateClass.MEASUREMENT
        device = entry.data["device"]
        self._attr_unique_id = f"{device.get('slug')}_{unique_suffix}"
        if state_key.startswith("dhw_"):
            self._attr_device_info = domestic_hot_water_device_info(hass, device)
        elif child_sdid is not None:
            child = next(
                child
                for child in secondary_devices(device)
                if child["sdid"] == child_sdid
            )
            self._attr_device_info = secondary_device_info(hass, device, child)
        elif state_key == "heating_modulation":
            self._attr_device_info = boiler_device_info(hass, device)
        elif state_key == "current_temperature":
            self._attr_device_info = heating_device_info(hass, device)
        else:
            self._attr_device_info = boiler_device_info(hass, device)
        self._attr_native_value = None
        self._attr_available = False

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
        if self.child_sdid is not None:
            thermostats = state.get("thermostats", {})
            child_state = thermostats.get(self.child_sdid, {})
            value = child_state.get(self.state_key)
        else:
            value = state.get(self.state_key)
        if self.state_key == "winter_summer_mode":
            value = (
                WINTER_SUMMER_MODE_STATES.get(value)
                if isinstance(value, int) and not isinstance(value, bool)
                else None
            )
            self._attr_available = value is not None
        else:
            self._attr_available = isinstance(value, (int, float)) and not isinstance(
                value, bool
            )
        self._attr_native_value = value if self._attr_available else None
        self.async_write_ha_state()


class FerroliProgramTemperatureSensor(SensorEntity):
    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(self, hass, entry, child):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.child_sdid = child["sdid"]
        self._attr_translation_key = "program_temperature"
        self._attr_unique_id = (
            f"{entry.data['device'].get('slug')}_{self.child_sdid}_program_temperature"
        )
        device_info = secondary_device_info(hass, entry.data["device"], child)
        self._attr_device_info = device_info
        registered_device = next(
            (
                device
                for device in dr.async_get(hass).devices
                if device.identifiers == device_info["identifiers"]
            ),
            None,
        )
        self.thermostat_device_id = (
            registered_device.id if registered_device is not None else None
        )
        self._attr_native_value = None
        self._attr_available = False
        self._attr_extra_state_attributes = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update
            )
        )
        self.async_on_remove(
            async_track_time_change(
                self.hass, self._handle_time_change, minute=[0, 30], second=0
            )
        )
        self._handle_update(self.runtime.state)

    async def async_update(self):
        await self.runtime.async_refresh_thermostat(self.child_sdid)

    @callback
    def _handle_time_change(self, _now):
        self._handle_update(self.runtime.state)

    @callback
    def _handle_update(self, state):
        schedule = state.get("thermostat_schedules", {}).get(self.child_sdid, {})
        programs = schedule.get("days")
        temperatures = schedule.get("temperatures")
        source = schedule.get("source")
        local_time = dt_util.now()
        attributes = {}
        if self.thermostat_device_id is not None:
            attributes["thermostat_device_id"] = self.thermostat_device_id
        if isinstance(programs, dict):
            active_slot = thermostat_program_active_slot_at(programs, local_time)
            if active_slot is not None:
                active_day, slot, active_band = active_slot
                start_minutes = slot * 30
                end_minutes = start_minutes + 30
                attributes["active_day"] = PROGRAM_DAYS[active_day]
                attributes["active_time_range"] = (
                    f"{start_minutes // 60:02d}:{start_minutes % 60:02d}-"
                    f"{end_minutes // 60:02d}:{end_minutes % 60:02d}"
                )
                attributes["active_band"] = f"T{active_band + 1}"
            for day, day_name in enumerate(PROGRAM_DAYS):
                slots = programs.get(day)
                if isinstance(slots, (list, tuple)) and len(slots) == 48:
                    attributes[day_name] = [slot + 1 for slot in slots]
            attributes["slot_value_mapping"] = "1 = T1, 2 = T2, 3 = T3"
        temperature_sources = schedule.get("temperature_sources")
        if (
            isinstance(temperature_sources, (list, tuple))
            and len(temperature_sources) == 3
        ):
            if "sent_unconfirmed" in temperature_sources:
                attributes["temperature_write_status"] = "sent_unconfirmed"
        complete_program = (
            isinstance(programs, dict)
            and set(programs) == set(range(7))
            and all(
                isinstance(programs[day], (list, tuple)) and len(programs[day]) == 48
                for day in range(7)
            )
        )
        complete_temperatures = (
            isinstance(temperatures, (list, tuple))
            and len(temperatures) == 3
            and all(
                isinstance(value, (int, float)) and not isinstance(value, bool)
                for value in temperatures
            )
        )
        value = None
        if (
            complete_program
            and complete_temperatures
            and source in ("last_sent_local_cache", "device_readback")
        ):
            value = thermostat_program_temperature_at(
                programs, temperatures, local_time
            )
        if isinstance(programs, dict) and isinstance(source, str):
            if source == "last_sent_local_cache":
                attributes["write_status"] = "sent"
        self._attr_available = value is not None
        self._attr_native_value = value
        self._attr_extra_state_attributes = attributes or None
        self.async_write_ha_state()


class FerroliRawDiagnosticSensor(SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = None
    _attr_native_unit_of_measurement = None
    _attr_has_entity_name = True

    def __init__(
        self,
        hass,
        entry,
        state_key,
        unique_suffix,
        translation_key,
        error_codes,
        has_model_catalogue=None,
    ):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.state_key = state_key
        self.error_codes = error_codes
        self.has_model_catalogue = (
            error_codes is not None
            if has_model_catalogue is None
            else has_model_catalogue
        )
        self._last_repair_signature = object()
        self._attr_translation_key = translation_key
        device = entry.data["device"]
        self._attr_unique_id = f"{device.get('slug')}_{unique_suffix}"
        self._attr_device_info = boiler_device_info(hass, device)
        self._attr_native_value = None
        self._attr_extra_state_attributes = None
        if state_key == "combined_error_code":
            self._attr_attribution = _localized_error_code_attribution(
                hass.config.language
            )
        self._attr_available = False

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
        if self.state_key == "combined_error_code":
            value = _boiler_error_code(state)
            self._attr_available = value is not None
            self._attr_native_value = value
            self._attr_extra_state_attributes = (
                _boiler_error_attributes(
                    value, self.hass.config.language, self.error_codes
                )
                if value is not None
                else None
            )
            signature = (
                value,
                self._attr_extra_state_attributes,
                self.hass.config.language,
                self.has_model_catalogue,
            )
            if signature != self._last_repair_signature:
                update_boiler_error_repair(
                    self.hass,
                    self.entry,
                    value,
                    self._attr_extra_state_attributes,
                    self.hass.config.language,
                    self.has_model_catalogue,
                )
                self._last_repair_signature = signature
        else:
            value = state.get(self.state_key)
            self._attr_available = isinstance(value, str)
            self._attr_native_value = value if self._attr_available else None
        self.async_write_ha_state()


class FerroliMetadataSensor(SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = None
    _attr_native_unit_of_measurement = None
    _attr_has_entity_name = True

    def __init__(self, hass, entry, source_key, field, translation_key, source):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.source_key = source_key
        self.field = field
        self.source = source
        self._attr_translation_key = translation_key
        self._attr_native_value = None
        self._attr_available = False
        if translation_key in DISABLED_BY_DEFAULT_METADATA_SENSORS:
            self._attr_entity_registry_enabled_default = False
        if source_key == "gateway" and field == "wifiSignal":
            self._attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
            self._attr_native_unit_of_measurement = SIGNAL_STRENGTH_DECIBELS_MILLIWATT
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._attr_unique_id = (
            f"{entry.data['device'].get('slug')}_metadata_{source_key}_{field}"
        )
        device = entry.data["device"]
        if source_key in ("gateway", "gateway_version"):
            self._attr_device_info = gateway_device_info(device)
        elif source_key == "boiler_info":
            self._attr_device_info = boiler_device_info(hass, device)
        else:
            self._attr_device_info = secondary_device_info(hass, device, source)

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
        if (
            self.source_key == "gateway"
            and self.field == "wifiSignal"
            and "gateway_wifi_signal" in state
        ):
            source = {"wifiSignal": state["gateway_wifi_signal"]}
        else:
            if self.source_key == "boiler_info":
                source = state.get("boiler_info")
            else:
                source = self.source
        value = (
            _metadata_sensor_value(source, self.field)
            if isinstance(source, dict)
            else None
        )
        self._attr_available = value is not None
        self._attr_native_value = value
        self.async_write_ha_state()

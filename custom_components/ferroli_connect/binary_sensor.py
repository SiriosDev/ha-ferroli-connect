"""Read-only boiler activity sensors."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import EntityCategory

from .codec import parse_boiler_error
from .const import CHILD_BOOLEAN_METADATA, DOMAIN, GATEWAY_BOOLEAN_METADATA
from .device_info import (
    boiler_device_info,
    domestic_hot_water_device_info,
    gateway_device_info,
    heating_device_info,
    secondary_device_identifier,
    secondary_device_info,
)


async def async_setup_entry(hass, entry, async_add_entities):
    device = entry.data["device"]
    entities = [
        FerroliActivitySensor(
            hass,
            entry,
            "heating_active",
            "heating_active",
            "heating_active",
            heating_device_info(hass, device),
        ),
        FerroliActivitySensor(
            hass,
            entry,
            "burner_active",
            "burner_active",
            "burner_active",
            boiler_device_info(hass, device),
        ),
        FerroliActivitySensor(
            hass,
            entry,
            "dhw_active",
            "domestic_hot_water_active",
            None,
            domestic_hot_water_device_info(hass, device),
        ),
        FerroliBoilerErrorSensor(hass, entry),
    ]
    entities.extend(
        FerroliMetadataBinarySensor(
            hass,
            entry,
            "gateway",
            field,
            translation_key,
            device,
            gateway_device_info(device),
        )
        for field, translation_key in GATEWAY_BOOLEAN_METADATA
        if _metadata_boolean_value(device.get(field)) is not None
    )
    children = device.get("child_devices")
    if isinstance(children, list):
        for index, child in enumerate(children):
            if (
                not isinstance(child, dict)
                or secondary_device_identifier(child) is None
            ):
                continue
            entities.extend(
                FerroliMetadataBinarySensor(
                    hass,
                    entry,
                    f"child_{index}",
                    field,
                    translation_key,
                    child,
                    secondary_device_info(hass, device, child),
                )
                for field, translation_key in CHILD_BOOLEAN_METADATA
                if _metadata_boolean_value(child.get(field)) is not None
            )
    async_add_entities(entities)


def _metadata_boolean_value(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized == "true":
            return True
        if normalized == "false":
            return False
    return None


class FerroliMetadataBinarySensor(BinarySensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_has_entity_name = True

    def __init__(
        self, hass, entry, source_key, field, translation_key, source, device_info
    ):
        self.hass = hass
        self.entry = entry
        self.runtime = hass.data[DOMAIN][entry.entry_id]
        self.source_key = source_key
        self.field = field
        self.source = source
        self._attr_translation_key = translation_key
        if field == "online":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
        self._attr_unique_id = (
            f"{entry.data['device'].get('slug')}_metadata_{source_key}_{field}"
        )
        self._attr_device_info = device_info
        self._attr_is_on = None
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
        if self.source_key == "gateway":
            raw_value = state.get(f"gateway_{self.field}", self.source.get(self.field))
        else:
            raw_value = self.source.get(self.field)
        value = _metadata_boolean_value(raw_value)
        self._attr_available = value is not None
        self._attr_is_on = value
        self.async_write_ha_state()


def _boiler_error_active(state):
    error = parse_boiler_error(
        state.get("device_error_raw"), state.get("error_info_raw")
    )
    return error["code"] != 0 if error else None


class FerroliActivitySensor(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_device_class = BinarySensorDeviceClass.HEAT

    def __init__(
        self, hass, entry, state_key, unique_suffix, translation_key, device_info
    ):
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
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, f"{DOMAIN}_{self.entry.entry_id}_update", self._handle_update
            )
        )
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
        self._attr_device_info = boiler_device_info(hass, device)
        self._attr_is_on = None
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
        error_active = _boiler_error_active(state)
        self._attr_available = error_active is not None
        self._attr_is_on = error_active
        self.async_write_ha_state()

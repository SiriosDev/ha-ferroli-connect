"""Device registry information shared by the integration platforms."""
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN


def boiler_device_info(device):
    return {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_boiler")},
        "translation_key": "boiler",
        "manufacturer": "Ferroli",
    }


def _boiler_device_id(hass, device):
    identifier = (DOMAIN, f"{device.get('slug')}_boiler")
    registry = dr.async_get(hass)
    parent = next((candidate for candidate in registry.devices
                   if candidate.identifiers == {identifier}), None)
    if parent is None:
        raise RuntimeError("Boiler device must be registered before its child devices")
    return parent.id


def heating_device_info(hass, device):
    return {
        "identifiers": {(DOMAIN, str(device.get("slug")))},
        "translation_key": "heating",
        "manufacturer": "Ferroli",
        "via_device_id": _boiler_device_id(hass, device),
    }


def domestic_hot_water_device_info(hass, device):
    return {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_dhw")},
        "translation_key": "domestic_hot_water",
        "manufacturer": "Ferroli",
        "via_device_id": _boiler_device_id(hass, device),
    }

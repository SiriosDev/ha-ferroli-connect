"""Device registry information shared by the integration platforms."""
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN


def gateway_device_info(device):
    info = {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_gateway")},
        "manufacturer": "Ferroli",
    }
    name = device.get("name")
    if isinstance(name, str) and name.strip():
        info["name"] = name.strip()
        info["translation_key"] = None
    else:
        info["translation_key"] = "gateway"
    return info


def _parent_device_id(hass, device_info):
    identifier = next(iter(device_info["identifiers"]))
    registry = dr.async_get(hass)
    parent = next((candidate for candidate in registry.devices
                   if candidate.identifiers == {identifier}), None)
    if parent is None:
        raise RuntimeError("Parent device must be registered before its child devices")
    return parent.id


def boiler_device_info(hass, device):
    return {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_boiler")},
        "translation_key": "boiler",
        "manufacturer": "Ferroli",
        "via_device_id": _parent_device_id(hass, gateway_device_info(device)),
    }


def heating_device_info(hass, device):
    return {
        "identifiers": {(DOMAIN, str(device.get("slug")))},
        "translation_key": "heating",
        "manufacturer": "Ferroli",
        "via_device_id": _parent_device_id(hass, gateway_device_info(device)),
    }


def domestic_hot_water_device_info(hass, device):
    return {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_dhw")},
        "translation_key": "domestic_hot_water",
        "manufacturer": "Ferroli",
        "via_device_id": _parent_device_id(hass, gateway_device_info(device)),
    }


def secondary_device_info(hass, device, child):
    identifier = secondary_device_identifier(child)
    if identifier is None:
        raise ValueError("A secondary device requires an identifier")
    info = {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_{identifier}")},
        "manufacturer": "Ferroli",
        "via_device_id": _parent_device_id(hass, heating_device_info(hass, device)),
    }
    if isinstance(child.get("name"), str) and child["name"]:
        info["name"] = child["name"]
    return info


def secondary_device_identifier(child):
    for field in ("sdid", "code", "slug"):
        value = child.get(field)
        if isinstance(value, str) and value:
            return value
    return None


def secondary_devices(device):
    children = device.get("child_devices", [])
    if not isinstance(children, list):
        return []
    devices = []
    seen_sdids = set()
    for child in children:
        if (not isinstance(child, dict)
                or not isinstance(child.get("sdid"), str)
                or not child["sdid"]
                or child["sdid"] in seen_sdids):
            continue
        seen_sdids.add(child["sdid"])
        devices.append(child)
    return devices

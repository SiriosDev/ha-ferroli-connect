"""Device registry information shared by the integration platforms."""

from homeassistant.helpers import device_registry as dr

from .const import DOMAIN


def gateway_device_info(device):
    info = {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_gateway")},
        "translation_key": "gateway",
        "manufacturer": "Ferroli",
    }
    serial_number = _device_info_text(device.get("device_code"))
    if serial_number is not None:
        info["serial_number"] = serial_number
    model = _device_info_text(device.get("product_code"))
    if model is not None:
        info["model"] = model
    mac_address = normalize_mac_address(device.get("mac_address"))
    if mac_address is not None:
        info["connections"] = {(dr.CONNECTION_NETWORK_MAC, mac_address)}
    return info


def _parent_device_id(hass, device_info):
    identifier = next(iter(device_info["identifiers"]))
    registry = dr.async_get(hass)
    parent = next(
        (
            candidate
            for candidate in registry.devices
            if candidate.identifiers == {identifier}
        ),
        None,
    )
    if parent is None:
        raise RuntimeError("Parent device must be registered before its child devices")
    return parent.id


def _device_info_text(value):
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return None


def normalize_mac_address(value):
    if not isinstance(value, str):
        return None
    text = value.strip()
    compact = text.replace(":", "").replace("-", "")
    if len(compact) != 12 or any(
        char not in "0123456789abcdefABCDEF" for char in compact
    ):
        return None
    return ":".join(compact[index : index + 2].upper() for index in range(0, 12, 2))


def boiler_device_info(hass, device, boiler_info=None):
    info = {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_boiler")},
        "translation_key": "boiler",
        "manufacturer": _device_info_text(
            boiler_info.get("brand") if isinstance(boiler_info, dict) else None
        )
        or "Ferroli",
        "via_device_id": _parent_device_id(hass, gateway_device_info(device)),
    }
    if isinstance(boiler_info, dict):
        model = _device_info_text(boiler_info.get("model"))
        serial_number = _device_info_text(boiler_info.get("sn"))
        if model is not None:
            info["model"] = model
        if serial_number is not None:
            info["serial_number"] = serial_number
    return info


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
    name = _device_info_text(child.get("name"))
    info = {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_{identifier}")},
        "manufacturer": "Ferroli",
        "via_device_id": _parent_device_id(hass, heating_device_info(hass, device)),
        "translation_key": "thermostat_named" if name else "thermostat",
    }
    if name:
        info["translation_placeholders"] = {"name": name}
    serial_number = _device_info_text(child.get("code"))
    if serial_number is not None:
        info["serial_number"] = serial_number
    sw_version = _device_info_text(child.get("version"))
    if sw_version is not None:
        info["sw_version"] = sw_version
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
        if (
            not isinstance(child, dict)
            or not isinstance(child.get("sdid"), str)
            or not child["sdid"]
            or child["sdid"] in seen_sdids
        ):
            continue
        seen_sdids.add(child["sdid"])
        devices.append(child)
    return devices

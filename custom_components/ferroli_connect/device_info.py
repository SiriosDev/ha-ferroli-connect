"""Device registry information shared by the integration platforms."""
from .const import DOMAIN


def boiler_device_info(device):
    return {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_boiler")},
        "translation_key": "boiler",
        "manufacturer": "Ferroli",
    }


def heating_device_info(device):
    return {
        "identifiers": {(DOMAIN, str(device.get("slug")))},
        "translation_key": "heating",
        "manufacturer": "Ferroli",
        "via_device": (DOMAIN, f"{device.get('slug')}_boiler"),
    }


def domestic_hot_water_device_info(device):
    return {
        "identifiers": {(DOMAIN, f"{device.get('slug')}_dhw")},
        "translation_key": "domestic_hot_water",
        "manufacturer": "Ferroli",
        "via_device": (DOMAIN, f"{device.get('slug')}_boiler"),
    }

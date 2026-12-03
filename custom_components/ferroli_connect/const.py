DOMAIN = "ferroli_connect"
BASE_URL = "https://eu-api.topband-cloud.com/"
APP_SLUG = "d970e7bd-35f6-46ee-8943-c32c77bc67aa"
CONF_DEVICE = "device"
CONFIRM_CONTROL = "confirm_control"
CONFIRM_BOILER_SETPOINTS = "confirm_boiler_setpoints"
PLATFORMS = ["climate", "binary_sensor", "sensor"]
NUMBER_PLATFORM = "number"


def get_entry_option(entry, key):
    """Read an option, falling back to values chosen during initial setup."""
    return entry.options.get(key, entry.data.get(key, False))

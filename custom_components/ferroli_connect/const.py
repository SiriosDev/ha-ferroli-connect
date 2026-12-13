DOMAIN = "ferroli_connect"
BASE_URL = "https://eu-api.topband-cloud.com/"
APP_SLUG = "d970e7bd-35f6-46ee-8943-c32c77bc67aa"
CONF_DEVICE = "device"
CONF_ERROR_CODE_MODEL = "error_code_model"
CONF_RAW_BOILER_POINTS_DEBUG = "raw_boiler_points_debug"
CONF_RAW_BOILER_POINTS_PHASE = "raw_boiler_points_phase"
ERROR_CODE_MODEL_NONE = "none"
DEFAULT_ERROR_CODE_MODEL = "bluehelix_hitech_rrt_c"
DEFAULT_RAW_BOILER_POINTS_PHASE = "ACS_CLOSED_BEFORE"
ERROR_CODE_MODELS = {
    DEFAULT_ERROR_CODE_MODEL: "BLUEHELIX HITECH RRT C",
    ERROR_CODE_MODEL_NONE: "None",
}
RAW_BOILER_POINTS_PHASES = (
    "ACS_CLOSED_BEFORE",
    "ACS_OPEN",
    "ACS_CLOSED_AFTER",
)
CONFIRM_CONTROL = "confirm_control"
CONFIRM_BOILER_SETPOINTS = "confirm_boiler_setpoints"
PLATFORMS = ["climate", "binary_sensor", "sensor"]
NUMBER_PLATFORM = "number"


def get_entry_option(entry, key, default=False):
    """Read an option, falling back to values chosen during initial setup."""
    return entry.options.get(key, entry.data.get(key, default))

DOMAIN = "ferroli_connect"
BASE_URL = "https://eu-api.topband-cloud.com/"
APP_SLUG = "d970e7bd-35f6-46ee-8943-c32c77bc67aa"
CONF_DEVICE = "device"
CONF_ERROR_CODE_MODEL = "error_code_model"
ERROR_CODE_MODEL_NONE = "none"
DEFAULT_ERROR_CODE_MODEL = "bluehelix_hitech_rrt_c"
ERROR_CODE_MODELS = {
    ERROR_CODE_MODEL_NONE: "None/Third party",
    DEFAULT_ERROR_CODE_MODEL: "BLUEHELIX HITECH RRT C",
    "bluehelix_alpha_c": "BLUEHELIX ALPHA C",
    "bluehelix_hitech_rrt_k_50": "BLUEHELIX HITECH RRT K 50",
    "bluehelix_theta_24_c": "BLUEHELIX THETA 24 C",
    "bluehelix_hitech_b_34_k_50": "BLUEHELIX HITECH B 34 K 50",
}
CONFIRM_CONTROL = "confirm_control"
CONFIRM_BOILER_SETPOINTS = "confirm_boiler_setpoints"
CONFIRM_WEEKLY_SCHEDULE = "confirm_weekly_schedule"
PLATFORMS = ["climate", "binary_sensor", "sensor"]
NUMBER_PLATFORM = "number"
GATEWAY_BOOLEAN_METADATA = (
    ("online", "gateway_online"),
    ("is_active", "gateway_is_active"),
)
CHILD_BOOLEAN_METADATA = (
    ("online", "child_device_online"),
)


def get_entry_option(entry, key, default=False):
    """Read an option, falling back to values chosen during initial setup."""
    return entry.options.get(key, entry.data.get(key, default))

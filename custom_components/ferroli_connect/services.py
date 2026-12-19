"""Home Assistant services for sending thermostat schedules."""
import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr

from .const import CONFIRM_WEEKLY_SCHEDULE, DOMAIN, get_entry_option
from .device_info import secondary_device_identifier, secondary_devices

SERVICE_SEND_WEEKLY_PROGRAM = "send_weekly_program"
SERVICE_SET_PROGRAM_SLOT = "set_program_slot"
SERVICE_READ_WEEKLY_PROGRAM = "read_weekly_program"

DAY_NAMES = (
    "sunday",
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
)


def _slot_value(value):
    if isinstance(value, bool) or not isinstance(value, int) or value not in (1, 2, 3):
        raise vol.Invalid("Slot value must be 1, 2, or 3 (T1, T2, or T3)")
    return value - 1


def _slot_selector_value(value):
    if isinstance(value, str) and value in ("1", "2", "3"):
        value = int(value)
    return _slot_value(value)


def _day_program(value):
    if not isinstance(value, list) or len(value) != 48:
        raise vol.Invalid("Each day must contain exactly 48 slots")
    return [_slot_value(slot) for slot in value]


def _day_program_to_user_values(value):
    return [slot + 1 for slot in value]


def _slot_index(value):
    if isinstance(value, str) and value.isdecimal():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value < 48:
        raise vol.Invalid("Slot must be an integer from 0 to 47")
    return value


def _slot_range(value):
    if not isinstance(value, dict):
        raise vol.Invalid("Slot range must be an object")
    start_keys = ("start_time", "slot")
    end_keys = ("end_time", "end_slot")
    if sum(key in value for key in start_keys) != 1:
        raise vol.Invalid("Provide exactly one start time")
    if sum(key in value for key in end_keys) > 1:
        raise vol.Invalid("Provide only one end time")
    start = value.get("start_time", value.get("slot"))
    end = value.get("end_time", value.get("end_slot"))
    if start is None:
        raise vol.Invalid("A start time is required")
    start = _slot_index(start)
    if end is None:
        end = start
    else:
        end = _slot_index(end)
    if end < start:
        raise vol.Invalid("End time must not be earlier than start time")
    normalized = dict(value)
    normalized["start_slot"] = start
    normalized["end_slot"] = end
    return normalized


_WEEKLY_PROGRAM_SCHEMA = vol.Schema({
    vol.Required(day): _day_program for day in DAY_NAMES
})


def _normalize_weekly_program_data(value):
    has_program = "program" in value
    has_daily_fields = any(day in value for day in DAY_NAMES)
    if has_program and has_daily_fields:
        raise vol.Invalid("Provide either the `program` field or separate daily schedule fields")
    if has_program:
        return {"device_id": value["device_id"], "program": value["program"]}
    if not all(day in value for day in DAY_NAMES):
        raise vol.Invalid("Provide all seven daily schedules")
    return {
        "device_id": value["device_id"],
        "program": {day: value[day] for day in DAY_NAMES},
    }


_SEND_WEEKLY_PROGRAM_SCHEMA = vol.All(
    vol.Schema(
        {
            vol.Required("device_id"): vol.All(str, vol.Length(min=1)),
            vol.Optional("program"): _WEEKLY_PROGRAM_SCHEMA,
            **{vol.Optional(day): _day_program for day in DAY_NAMES},
        },
        extra=vol.PREVENT_EXTRA,
    ),
    _normalize_weekly_program_data,
)
_SET_PROGRAM_SLOT_SCHEMA = vol.Schema({
    vol.Required("device_id"): vol.All(str, vol.Length(min=1)),
    vol.Required("day"): vol.In(DAY_NAMES),
    vol.Optional("slot"): _slot_index,
    vol.Optional("start_time"): _slot_index,
    vol.Optional("end_slot"): _slot_index,
    vol.Optional("end_time"): _slot_index,
    vol.Required("value"): _slot_selector_value,
}, extra=vol.PREVENT_EXTRA, required=True)


_SET_PROGRAM_SLOT_SCHEMA = vol.All(_SET_PROGRAM_SLOT_SCHEMA, _slot_range)
_READ_WEEKLY_PROGRAM_SCHEMA = vol.Schema({
    vol.Required("device_id"): vol.All(str, vol.Length(min=1)),
    vol.Optional("day"): vol.In(DAY_NAMES),
    vol.Optional("timeout", default=10): vol.All(
        vol.Coerce(int), vol.Range(min=1, max=120)
    ),
})


def _runtime_for_device(hass: HomeAssistant, device_id: str):
    registered_device = dr.async_get(hass).async_get(device_id)
    if registered_device is None:
        raise HomeAssistantError("Selected device is not registered")

    matches = []
    runtimes = hass.data.get(DOMAIN, {})
    for runtime in runtimes.values():
        entry = runtime.entry
        if entry.entry_id != registered_device.config_entry_id:
            continue
        device = entry.data.get("device", {})
        if not isinstance(device, dict):
            continue
        gateway_slug = device.get("slug")
        if not isinstance(gateway_slug, str) or not gateway_slug:
            continue
        for child in secondary_devices(device):
            sdid = child.get("sdid")
            identifier = secondary_device_identifier(child)
            if not isinstance(sdid, str) or not sdid or not identifier:
                continue
            expected_identifier = (DOMAIN, f"{gateway_slug}_{identifier}")
            if expected_identifier in registered_device.identifiers:
                matches.append((runtime, sdid))

    if len(matches) != 1:
        raise HomeAssistantError(
            "Selected device must identify exactly one configured thermostat"
        )
    return matches[0]


def _require_enabled(runtime) -> None:
    if not get_entry_option(runtime.entry, CONFIRM_WEEKLY_SCHEDULE):
        raise HomeAssistantError(
            "Enable schedule sending in the integration options first"
        )


async def _async_send_weekly_program(call: ServiceCall) -> dict[str, int | str]:
    runtime, sdid = _runtime_for_device(call.hass, call.data["device_id"])
    _require_enabled(runtime)
    programs = {
        day_index: call.data["program"][day_name]
        for day_index, day_name in enumerate(DAY_NAMES)
    }
    return await runtime.send_thermostat_weekly_program(sdid, programs)


async def _async_set_program_slot(call: ServiceCall) -> dict[str, int | str]:
    runtime, sdid = _runtime_for_device(call.hass, call.data["device_id"])
    _require_enabled(runtime)
    return await runtime.send_thermostat_program_slot(
        sdid,
        DAY_NAMES.index(call.data["day"]),
        call.data["start_slot"],
        call.data["value"],
        end_slot=call.data["end_slot"],
    )


async def _async_read_weekly_program(call: ServiceCall) -> dict:
    runtime, sdid = _runtime_for_device(call.hass, call.data["device_id"])
    _require_enabled(runtime)
    result = await runtime.read_thermostat_weekly_program(
        sdid,
        day=(
            DAY_NAMES.index(call.data["day"])
            if "day" in call.data else None
        ),
        timeout=call.data["timeout"],
    )
    return {
        "status": "read" if not result["errors"] else "partial",
        "program": {
            DAY_NAMES[day]: _day_program_to_user_values(slots)
            for day, slots in result["program"].items()
        },
        "errors": {
            DAY_NAMES[day]: error
            for day, error in result["errors"].items()
        },
    }


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    definitions = (
        (
            SERVICE_SEND_WEEKLY_PROGRAM,
            _async_send_weekly_program,
            _SEND_WEEKLY_PROGRAM_SCHEMA,
        ),
        (
            SERVICE_SET_PROGRAM_SLOT,
            _async_set_program_slot,
            _SET_PROGRAM_SLOT_SCHEMA,
        ),
        (
            SERVICE_READ_WEEKLY_PROGRAM,
            _async_read_weekly_program,
            _READ_WEEKLY_PROGRAM_SCHEMA,
        ),
    )
    for service, handler, schema in definitions:
        if not hass.services.has_service(DOMAIN, service):
            hass.services.async_register(
                DOMAIN,
                service,
                handler,
                schema=schema,
                supports_response=SupportsResponse.ONLY,
            )

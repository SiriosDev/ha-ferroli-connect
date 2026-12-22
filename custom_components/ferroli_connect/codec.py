"""Ferroli boiler packet codec based on the shipped Topband SDK classes.

Frame and TLV layout follows MessagePacket, Message, BoilerID,
BoilerRelayState, and WarmingWaterTargetTemperature in the APK export.
"""

from __future__ import annotations

import math
import time
from datetime import datetime

PACKET_CONTROL = 2
PACKET_QUERY = 1
BOILER_ID_FLAG = 8228  # Message.BOILER_ID
BOILER_ID = 1431677610  # BoilerID default (0x5555554a)
RELAY_FLAG = 8209
HEATING_ACTIVE_FLAG = 8224  # 0x2020; observed 0=active, 1=inactive
HEATING_TARGET_FLAG = 8203  # Read-only telemetry flag (0x200B)
HEATING_CURRENT_FLAG = 0x2000
HEATING_DHW_CURRENT_FLAG = 0x2002
HEATING_DHW_TARGET_FLAG = 0x2003  # Read-only telemetry flag
HEATING_MODULATION_FLAG = 0x2023  # Boiler heating modulation percentage
FLAME_STATUS_FLAG = 0x201A
DHW_STATE_FLAG = 0x2014
DHW_STATE_VALUES = {0x00: False, 0x0A: False, 0x0C: True}
WATER_PRESSURE_FLAG = 0x2019
WINTER_SUMMER_MODE_FLAG = 0x2018
THERMOSTAT_ID_FLAG = 0x0017  # ThermostatID2.java: super((short) 23), decimal.
THERMOSTAT_MANUAL_TEMP_FLAG = 0x1010
THERMOSTAT_OVERRIDE_TEMP_FLAG = 0x1017
THERMOSTAT_MANUAL_TEMP_FLAGS_BY_FIRMWARE = {
    "0000001f": 0x1004,
    "0000002e": 0x1010,
}
THERMOSTAT_OVERRIDE_STATE_FLAG = 0x1016
THERMOSTAT_MODE_FLAG = 0x100F
THERMOSTAT_PROGRAM_FLAGS = (
    0x101D,  # Sunday
    0x101E,  # Monday
    0x101F,  # Tuesday
    0x1020,  # Wednesday
    0x1021,  # Thursday
    0x1022,  # Friday
    0x1023,  # Saturday
)
THERMOSTAT_PROGRAM_SLOT_COUNT = 48
THERMOSTAT_PROGRAM_TEMPERATURE_FLAGS = (0x1006, 0x1005, 0x1004)
THERMOSTAT_PROGRAM_TEMPERATURE_POINTS = (0x1006, 0x1005, 0x1004)
THERMOSTAT_POINT_WRAPPERS = ("thermostat_points", "points", "results", "data", "values")

THERMOSTAT_MODE_PROGRAMMING = 0
THERMOSTAT_MODE_MANUAL = 1
THERMOSTAT_MODE_VACATION = 2
THERMOSTAT_MODE_OFF = 4


def thermostat_manual_temperature_flag(
    device: dict | None, child: dict | None = None
) -> int:
    """Select the manual setpoint point from the thermostat firmware profile."""
    children = device.get("child_devices", []) if isinstance(device, dict) else []
    if child is None and len(children) == 1 and isinstance(children[0], dict):
        child = children[0]
    firmware = child.get("version") if isinstance(child, dict) else None
    if isinstance(firmware, str):
        return THERMOSTAT_MANUAL_TEMP_FLAGS_BY_FIRMWARE.get(
            firmware.lower(), THERMOSTAT_MANUAL_TEMP_FLAG
        )
    return THERMOSTAT_MANUAL_TEMP_FLAG


def _thermostat_point_payload(payload):
    if not isinstance(payload, dict):
        return {}
    for wrapper in THERMOSTAT_POINT_WRAPPERS:
        candidate = payload.get(wrapper)
        if isinstance(candidate, dict):
            return candidate
    return payload


def _thermostat_raw_point(payload, point: str):
    for key in (point, point.upper(), f"0x{point}", f"0x{point.upper()}"):
        raw = payload.get(key)
        if raw is not None:
            return raw
    return None


def parse_thermostat_points(
    payload, *, manual_temp_flag: int = THERMOSTAT_MANUAL_TEMP_FLAG
) -> dict[str, float | bool]:
    """Parse thermostat points and only derive a source-backed active target."""
    payload = _thermostat_point_payload(payload)
    if not payload:
        return {}

    def raw_point(point: str):
        return _thermostat_raw_point(payload, point)

    def temperature(point: str):
        raw = raw_point(point)
        if (
            not isinstance(raw, str)
            or len(raw) != 4
            or any(character not in "0123456789abcdefABCDEF" for character in raw)
        ):
            return None
        value = int(raw, 16) / 10
        return value if value <= 100 else None

    def byte_value(point: str):
        raw = raw_point(point)
        if (
            not isinstance(raw, str)
            or len(raw) != 2
            or any(character not in "0123456789abcdefABCDEF" for character in raw)
        ):
            return None
        return int(raw, 16)

    parsed = {}
    current = temperature("1000")
    base_target = temperature("1001")
    if current is not None:
        parsed["room_temperature"] = current
    if base_target is not None:
        parsed["room_base_target_temperature"] = base_target

    saved_override = temperature("1017")
    if saved_override is not None:
        parsed["room_override_target_temperature"] = saved_override
    override_active = byte_value("1016")
    if override_active in (0, 1):
        parsed["room_override_active"] = override_active == 1

    manual_point = f"{manual_temp_flag:04x}"
    # APK thermostat mode 1 is manual; the manual point depends on firmware.
    mode = byte_value("100F")
    if mode in (
        THERMOSTAT_MODE_PROGRAMMING,
        THERMOSTAT_MODE_MANUAL,
        THERMOSTAT_MODE_VACATION,
        THERMOSTAT_MODE_OFF,
    ):
        parsed["room_mode"] = mode
    manual_target = temperature(manual_point)
    if manual_target is not None:
        parsed["room_manual_target_temperature"] = manual_target

    for band, point in enumerate(THERMOSTAT_PROGRAM_TEMPERATURE_POINTS):
        value = temperature(f"{point:04x}")
        if value is None or value > 35 or (band > 0 and value <= 4):
            continue
        parsed[f"program_temperature_t{band + 1}"] = value
    return parsed


def thermostat_id(sdid: str) -> bytes:
    if (
        not isinstance(sdid, str)
        or len(sdid) != 8
        or any(c not in "0123456789abcdefABCDEF" for c in sdid)
    ):
        raise ValueError("Thermostat child ID must be exactly 8 hexadecimal characters")
    return bytes.fromhex(sdid)


def _thermostat_temperature_command(
    sdid: str, temperature: float, temperature_flag: int, **header
) -> bytes:
    try:
        value = float(temperature)
    except (TypeError, ValueError):
        raise ValueError("Temperature must be a finite value from 5 to 35 °C") from None
    if not math.isfinite(value) or not 5 <= value <= 35:
        raise ValueError("Temperature must be a finite 0.1 °C step from 5 to 35 °C")
    deci = round(value * 10)
    if abs(value * 10 - deci) > 1e-7:
        raise ValueError("Temperature must be a finite 0.1 °C step from 5 to 35 °C")
    # APK ThermostatActivity chains the temperature point before thermostat(therid).
    return control_packet(
        [
            (temperature_flag, deci.to_bytes(2, "big")),
            (THERMOSTAT_ID_FLAG, thermostat_id(sdid)),
        ],
        **header,
    )


def thermostat_temperature_command(
    sdid: str,
    temperature: float,
    *,
    manual_temp_flag: int = THERMOSTAT_MANUAL_TEMP_FLAG,
    **header,
) -> bytes:
    return _thermostat_temperature_command(
        sdid, temperature, manual_temp_flag, **header
    )


def thermostat_override_temperature_command(
    sdid: str, temperature: float, **header
) -> bytes:
    return _thermostat_temperature_command(
        sdid, temperature, THERMOSTAT_OVERRIDE_TEMP_FLAG, **header
    )


def thermostat_override_state_command(sdid: str, active: bool, **header) -> bytes:
    if not isinstance(active, bool):
        raise ValueError("Thermostat override state must be a boolean")
    value = b"\x01" if active else b"\x00"
    return control_packet(
        [
            (THERMOSTAT_OVERRIDE_STATE_FLAG, value),
            (THERMOSTAT_ID_FLAG, thermostat_id(sdid)),
        ],
        **header,
    )


def thermostat_mode_command(sdid: str, mode: int, **header) -> bytes:
    """Build a thermostat mode command for supported modes."""
    if isinstance(mode, bool) or mode not in (
        THERMOSTAT_MODE_PROGRAMMING,
        THERMOSTAT_MODE_MANUAL,
        THERMOSTAT_MODE_VACATION,
        THERMOSTAT_MODE_OFF,
    ):
        raise ValueError("Unsupported thermostat mode")
    return control_packet(
        [
            (THERMOSTAT_MODE_FLAG, bytes((mode,))),
            (THERMOSTAT_ID_FLAG, thermostat_id(sdid)),
        ],
        **header,
    )


def _thermostat_program_data(slots: list[int] | tuple[int, ...]) -> bytes:
    if (
        not isinstance(slots, (list, tuple))
        or len(slots) != THERMOSTAT_PROGRAM_SLOT_COUNT
    ):
        raise ValueError("Thermostat day schedule must contain exactly 48 slots")
    packed = bytearray(26)
    for index, value in enumerate(slots):
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value not in (0, 1, 2)
        ):
            raise ValueError("Thermostat schedule slots must be 0, 1, or 2")
        byte_index = 23 - index // 2
        if index % 2 == 0:
            packed[byte_index] = value << 4
        else:
            packed[byte_index] |= value
    packed[24] = 24
    packed[25] = 0
    return bytes(packed)


def parse_thermostat_program_data(payload: bytes) -> list[int]:
    """Decode the 26-byte daily Program payload reported by the SDK."""
    if not isinstance(payload, (bytes, bytearray)) or len(payload) != 26:
        raise ValueError("Thermostat Program payload must contain exactly 26 bytes")
    if payload[24] != 24 or payload[25] != 0:
        raise ValueError("Thermostat Program payload has an unsupported header")

    slots = []
    for index in range(THERMOSTAT_PROGRAM_SLOT_COUNT):
        byte_value = payload[23 - index // 2]
        value = byte_value >> 4 if index % 2 == 0 else byte_value & 0x0F
        if value not in (0, 1, 2):
            raise ValueError("Thermostat Program contains an unsupported slot value")
        slots.append(value)
    return slots


def parse_thermostat_program_points(payload) -> dict[int, list[int]]:
    """Decode the daily Program fields returned by the thermostat REST API."""
    points = _thermostat_point_payload(payload)
    programs = {}
    for day, flag in enumerate(THERMOSTAT_PROGRAM_FLAGS):
        raw = _thermostat_raw_point(points, f"{flag:04x}")
        if (
            not isinstance(raw, str)
            or len(raw) != 52
            or any(character not in "0123456789abcdefABCDEF" for character in raw)
        ):
            continue
        try:
            programs[day] = parse_thermostat_program_data(bytes.fromhex(raw))
        except ValueError:
            continue
    return programs


def thermostat_program_query(sdid: str, day: int, **header) -> bytes:
    """Build the SDK Query packet for one thermostat schedule day."""
    if isinstance(day, bool) or not isinstance(day, int) or not 0 <= day < 7:
        raise ValueError("Thermostat schedule day must be an integer from 0 to 6")
    messages = [
        (THERMOSTAT_ID_FLAG, thermostat_id(sdid)),
        (THERMOSTAT_PROGRAM_FLAGS[day], _thermostat_program_data([0] * 48)),
        (0x0005, b"\x01"),
        (0x0006, b"\x00"),
    ]
    packet = control_packet(messages, **header)
    return PACKET_QUERY.to_bytes(2, "big") + packet[2:]


def parse_thermostat_program_response(packet: bytes, day: int) -> list[int]:
    """Extract the requested day's Program from an MQTT response packet."""
    if isinstance(day, bool) or not isinstance(day, int) or not 0 <= day < 7:
        raise ValueError("Thermostat schedule day must be an integer from 0 to 6")
    _, messages = parse_packet(packet)
    flag = THERMOSTAT_PROGRAM_FLAGS[day]
    if flag not in messages:
        raise ValueError("Thermostat response does not contain the requested day")
    return parse_thermostat_program_data(messages[flag])


def _thermostat_program_temperature_tenths(
    temperature: float, *, step: float = 0.5
) -> int:
    if isinstance(temperature, bool):
        raise ValueError("Thermostat schedule temperature must be from 5 to 35 °C")
    try:
        value = float(temperature)
    except (TypeError, ValueError):
        raise ValueError(
            "Thermostat schedule temperature must be from 5 to 35 °C"
        ) from None
    if not math.isfinite(value) or not 5 <= value <= 35:
        raise ValueError("Thermostat schedule temperature must be from 5 to 35 °C")
    scaled = value / step
    if abs(scaled - round(scaled)) > 1e-7:
        raise ValueError(f"Thermostat schedule temperature must use {step:g} °C steps")
    return round(value * 10)


def thermostat_program_temperature_command(
    sdid: str, band: int, temperature: float, **header
) -> bytes:
    """Build a T1/T2/T3 temperature write using the reported SDK flags."""
    if (
        isinstance(band, bool)
        or not isinstance(band, int)
        or not 0 <= band < len(THERMOSTAT_PROGRAM_TEMPERATURE_FLAGS)
    ):
        raise ValueError("Thermostat schedule temperature band must be 0, 1, or 2")
    tenths = _thermostat_program_temperature_tenths(temperature)

    messages = [
        (THERMOSTAT_ID_FLAG, thermostat_id(sdid)),
        (
            THERMOSTAT_PROGRAM_TEMPERATURE_FLAGS[band],
            tenths.to_bytes(2, "big"),
        ),
    ]
    return control_packet(messages, **header)


def thermostat_program_temperatures_command(
    sdid: str,
    temperatures: list[float] | tuple[float, ...],
    *,
    changed_band: int,
    **header,
) -> bytes:
    """Build the SDK's complete Comfort, Economy, Frost temperature update."""
    if (
        isinstance(changed_band, bool)
        or not isinstance(changed_band, int)
        or not 0 <= changed_band < len(THERMOSTAT_PROGRAM_TEMPERATURE_FLAGS)
    ):
        raise ValueError("Thermostat schedule temperature band must be 0, 1, or 2")
    if not isinstance(temperatures, (list, tuple)) or len(temperatures) != 3:
        raise ValueError("Thermostat schedule requires exactly three temperatures")

    tenths = [
        _thermostat_program_temperature_tenths(
            temperature, step=0.5 if band == changed_band else 0.1
        )
        for band, temperature in enumerate(temperatures)
    ]
    messages = [(THERMOSTAT_ID_FLAG, thermostat_id(sdid))]
    messages.extend(
        (
            THERMOSTAT_PROGRAM_TEMPERATURE_FLAGS[band],
            tenths[band].to_bytes(2, "big"),
        )
        for band in (2, 1, 0)
    )
    return control_packet(messages, **header)


def _thermostat_program_active_slot(
    programs: dict[int, list[int] | tuple[int, ...]], local_time: datetime
) -> tuple[int, int, int] | None:
    day = (local_time.weekday() + 1) % 7
    day_slots = programs.get(day)
    if day_slots is None:
        return None
    _thermostat_program_data(day_slots)
    slot = local_time.hour * 2 + local_time.minute // 30
    return day, slot, day_slots[slot]


def thermostat_program_active_slot_at(
    programs: dict[int, list[int] | tuple[int, ...]], local_time: datetime
) -> tuple[int, int, int] | None:
    """Return the active Sunday-based day, half-hour slot, and T1/T2/T3 band."""
    if (
        not isinstance(local_time, datetime)
        or local_time.tzinfo is None
        or local_time.utcoffset() is None
    ):
        raise ValueError("Thermostat schedule requires an aware local datetime")
    if not isinstance(programs, dict):
        raise ValueError("Thermostat schedules must be a day-to-slot mapping")
    return _thermostat_program_active_slot(programs, local_time)


def thermostat_program_temperature_at(
    programs: dict[int, list[int] | tuple[int, ...]],
    temperatures: list[float] | tuple[float, ...] | None,
    local_time: datetime,
) -> float | None:
    """Return the scheduled target for an aware local datetime, if available."""
    if (
        not isinstance(local_time, datetime)
        or local_time.tzinfo is None
        or local_time.utcoffset() is None
    ):
        raise ValueError("Thermostat schedule requires an aware local datetime")
    if not isinstance(programs, dict):
        raise ValueError("Thermostat schedules must be a day-to-slot mapping")
    if temperatures is None:
        return None
    if not isinstance(temperatures, (list, tuple)) or len(temperatures) != 3:
        raise ValueError("Thermostat schedule requires exactly three temperatures")

    temperature_tenths = []
    for band, value in enumerate(temperatures):
        if isinstance(value, bool):
            raise ValueError("Thermostat schedule temperature is invalid")
        try:
            numeric_value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Thermostat schedule temperature is invalid") from None
        if (
            not math.isfinite(numeric_value)
            or not 0 <= numeric_value <= 35
            or (band > 0 and numeric_value <= 4)
        ):
            raise ValueError("Thermostat schedule temperature is invalid")
        tenths = round(numeric_value * 10)
        if abs(numeric_value * 10 - tenths) > 1e-7:
            raise ValueError("Thermostat schedule temperature must use 0.1 °C steps")
        temperature_tenths.append(tenths)
    active_slot = _thermostat_program_active_slot(programs, local_time)
    if active_slot is None:
        return None
    band = active_slot[2]
    return temperature_tenths[band] / 10


def thermostat_program_command(
    sdid: str, programs: dict[int, list[int] | tuple[int, ...]], **header
) -> bytes:
    """Build a schedule write for one or more days; Sunday is day zero."""
    if not isinstance(programs, dict) or not programs:
        raise ValueError("At least one thermostat day schedule is required")
    if any(
        isinstance(day, bool)
        or not isinstance(day, int)
        or not 0 <= day < len(THERMOSTAT_PROGRAM_FLAGS)
        for day in programs
    ):
        raise ValueError("Thermostat schedule day must be an integer from 0 to 6")

    messages = [(THERMOSTAT_ID_FLAG, thermostat_id(sdid))]
    messages.extend(
        (
            THERMOSTAT_PROGRAM_FLAGS[day],
            _thermostat_program_data(programs[day]),
        )
        for day in range(len(THERMOSTAT_PROGRAM_FLAGS))
        if day in programs
    )
    return control_packet(messages, **header)


def tlv(flag: int, payload: bytes) -> bytes:
    if not 0 <= flag <= 0xFFFF or len(payload) > 0xFFFF:
        raise ValueError("TLV value out of range")
    return flag.to_bytes(2, "big") + len(payload).to_bytes(2, "big") + payload


def control_packet(
    messages: list[tuple[int, bytes]],
    *,
    msg_id: int = 1,
    timestamp_ms: int | None = None,
    timezone_offset_hours: int = 12,
) -> bytes:
    """Build exact 22-byte header plus TLVs; dynamic fields are injectable for fixtures."""
    if not 0 <= msg_id <= 255 or not 0 <= timezone_offset_hours <= 255:
        raise ValueError("header value out of range")
    stamp = int(time.time() * 1000) if timestamp_ms is None else timestamp_ms
    if not 0 <= stamp <= 0xFFFFFFFFFFFFFFFF:
        raise ValueError("timestamp out of range")
    body = b"".join(tlv(flag, data) for flag, data in messages)
    return (
        PACKET_CONTROL.to_bytes(2, "big")
        + bytes((19, msg_id, 1))
        + bytes(8)
        + stamp.to_bytes(8, "big")
        + bytes((timezone_offset_hours,))
        + body
    )


def query_packet(
    *, msg_id: int = 1, timestamp_ms: int | None = None, timezone_offset_hours: int = 12
) -> bytes:
    """Build the APK's full type-1 QUERY frame, including its repeated TLV.

    BoilerActivity.initData() supplies these zero/default values in this order.
    MessagePacket.addMessage() and toBytes() preserve both flag-8203 entries
    (target temperature and max setting); do not deduplicate this APK quirk.
    """
    packet = control_packet(
        [
            (0x2000, b"\x00\x00"),  # warmingWaterRealTemp(0)
            (0x200B, b"\x00\x00"),  # warmingWaterTargetTemp(0)
            (0x2007, b"\x00"),  # warmingMaxTemp(0)
            (0x2008, b"\x00"),  # warmingMinTemp(0)
            (0x200B, b"\x00\x00"),  # warmingMaxSetPoint(0), same APK flag
            (0x2002, b"\x00\x00"),  # bathWaterRealTemp(0)
            (0x2003, b"\x00\x00"),  # bathWaterTargetTemp(0)
            (0x2009, b"\x00"),  # bathMaxTemp(0)
            (0x200A, b"\x00"),  # bathMinTemp(0)
            (0x2022, b"\x01"),  # windPressureSwitch(true)
            (0x2018, b"\x00"),  # winterSummerMode(0)
            (0x201B, b"\x01"),  # waterSupplySwitch(true)
            (0x201A, b"\x00"),  # flameStatus(false)
            (0x2020, b"\x01"),  # warmingUpStatus(true)
            (0x200E, b"\x00"),  # deviceError()
            (0x200D, b"\x00"),  # ErrorInfo()
            (0x201C, b"\x00"),  # fuelGasType()
            (0x201E, b"\x00"),  # deviceFunctionType()
            (0x201D, b"\x00"),  # deviceInstallationType()
            (0x200F, b"\x00"),  # boilerControllType()
            (0x2019, b"\x00"),  # waterPressure(0.0)
            (0x2023, b"\x00"),  # pwmValue(0)
            (0x2027, b"\x00\x00"),  # ReturnWaterTemp(0)
            (0x2028, b"\x00\x00"),  # OutWaterTemp(0)
            (0x200C, b"\x00\x00"),  # outTemp(0.0)
            (0x2025, b"\x00"),  # FlueTemperature(0)
            (0x2026, b"\x00\x00"),  # WaterRate(0.0)
            (0x2004, b"\x00"),  # outTemperaturePayState(0)
            (BOILER_ID_FLAG, BOILER_ID.to_bytes(4, "big")),  # boiler()
        ],
        msg_id=msg_id,
        timestamp_ms=timestamp_ms,
        timezone_offset_hours=timezone_offset_hours,
    )
    return PACKET_QUERY.to_bytes(2, "big") + packet[2:]


def parse_packet(packet: bytes) -> tuple[int, dict[int, bytes]]:
    """Strictly parse header/TLVs; reject truncation and duplicate flags."""
    if len(packet) < 22:
        raise ValueError("packet shorter than header")
    kind = int.from_bytes(packet[:2], "big")
    values: dict[int, bytes] = {}
    info_length = packet[2]
    if info_length < 19:
        raise ValueError("invalid info section length")
    cursor = 3 + info_length
    if cursor > len(packet):
        raise ValueError("info section exceeds packet")
    while cursor < len(packet):
        if len(packet) - cursor < 4:
            raise ValueError("truncated TLV header")
        flag = int.from_bytes(packet[cursor : cursor + 2], "big")
        size = int.from_bytes(packet[cursor + 2 : cursor + 4], "big")
        cursor += 4
        if size > len(packet) - cursor:
            raise ValueError("truncated TLV payload")
        if flag in values:
            raise ValueError("duplicate TLV flag")
        values[flag] = packet[cursor : cursor + size]
        cursor += size
    return kind, values


def relay_command(open_relay: bool, **header) -> bytes:
    # Source: builder.boilerRelayState(2) opens; every other integer closes.
    status = 2 if open_relay else 1
    return control_packet(
        [
            (BOILER_ID_FLAG, BOILER_ID.to_bytes(4, "big")),
            (RELAY_FLAG, bytes((status,))),
        ],
        **header,
    )


def relay_is_open(payload: bytes) -> bool | None:
    if len(payload) != 1:
        return None
    value = payload[0]
    if value == 2:
        return True
    if value in (1, 16):
        return False
    return None


def target_temperature(payload: bytes) -> float | None:
    if len(payload) != 2:
        return None
    return int.from_bytes(payload, "big") / 10


def water_pressure(payload: bytes) -> float | None:
    if len(payload) != 1:
        return None
    return payload[0] / 10


def parse_boiler_error(device_error_raw, error_info_raw=None) -> dict | None:
    """Derive Ferroli's displayed error code from the two raw error fields."""
    if not isinstance(device_error_raw, str) or not device_error_raw.lower().startswith(
        "0x"
    ):
        return None
    try:
        error_code = int(device_error_raw[2:], 16)
    except ValueError:
        return None
    if error_code == 0:
        return {"code": 0, "type": None, "display": "0"}

    error_type = None
    if isinstance(error_info_raw, str) and error_info_raw.lower().startswith("0x"):
        try:
            error_type = (int(error_info_raw[2:], 16) >> 1) & 1
        except ValueError:
            pass
    prefix = "A" if error_type == 1 else "F"
    return {
        "code": error_code,
        "type": error_type,
        "display": f"{prefix}{error_code:02d}" if error_type is not None else None,
    }


def _boiler_target_command(flag: int, temp_c: float, **header) -> bytes:
    if isinstance(temp_c, bool) or not isinstance(temp_c, (int, float)):
        raise ValueError("temperature must be a finite whole number of Celsius")
    value = float(temp_c)
    if not math.isfinite(value) or not value.is_integer() or not 0 <= value <= 6553.5:
        raise ValueError("temperature must be a finite whole number of Celsius")
    deci_c = int(value * 10)
    # TLV order and payload were live readback-verified on a real boiler 2026-11-09.
    return control_packet(
        [
            (flag, deci_c.to_bytes(2, "big")),
            (BOILER_ID_FLAG, BOILER_ID.to_bytes(4, "big")),
        ],
        **header,
    )


def target_command(temp_c: float, **header) -> bytes:
    return _boiler_target_command(HEATING_TARGET_FLAG, temp_c, **header)


def dhw_target_command(temp_c: float, **header) -> bytes:
    return _boiler_target_command(HEATING_DHW_TARGET_FLAG, temp_c, **header)


def parse_boiler_points(payload) -> dict:
    """Parse the source-mapped hexadecimal REST boiler_points payload."""
    if not isinstance(payload, dict):
        return {}
    for wrapper in ("boiler_points", "points", "results", "data", "values"):
        candidate = payload.get(wrapper)
        if isinstance(candidate, dict):
            payload = candidate
            break

    def point(flag: int):
        raw = payload.get(f"{flag:04X}")
        if raw is None:
            raw = payload.get(f"{flag:04x}")
        if raw is None:
            raw = payload.get(f"0x{flag:04X}")
        if raw is None:
            raw = payload.get(f"0x{flag:04x}")
        if not isinstance(raw, str):
            return None
        value = raw.strip().replace(" ", "")
        if not value or any(
            character not in "0123456789abcdefABCDEF" for character in value
        ):
            return None
        try:
            return bytes.fromhex(value)
        except ValueError:
            return None

    def temperature(flag: int) -> float | None:
        raw = point(flag)
        if raw is None or len(raw) != 2:
            return None
        return int.from_bytes(raw, "big") / 10

    def byte(flag: int) -> int | None:
        raw = point(flag)
        if raw is None or len(raw) != 1:
            return None
        return raw[0]

    state = {}
    for flag, key in (
        (HEATING_CURRENT_FLAG, "current_temperature"),
        (HEATING_DHW_CURRENT_FLAG, "dhw_current_temperature"),
        (HEATING_DHW_TARGET_FLAG, "dhw_target_temperature"),
    ):
        value = temperature(flag)
        if value is not None:
            state[key] = value
    for flag, key in (
        (HEATING_TARGET_FLAG, "target_temperature"),
        (HEATING_TARGET_FLAG, "heating_water_target_temperature"),
    ):
        value = temperature(flag)
        if value is not None:
            state[key] = value

    raw = point(WATER_PRESSURE_FLAG)
    if raw is not None:
        value = water_pressure(raw)
        if value is not None:
            state["water_pressure"] = value

    mode = byte(WINTER_SUMMER_MODE_FLAG)
    if mode in (0, 1, 2):
        state["winter_summer_mode"] = mode

    flame = byte(FLAME_STATUS_FLAG)
    if flame in (0, 1):
        state["burner_active"] = flame == 1

    heating = byte(HEATING_ACTIVE_FLAG)
    if heating in (0, 1):
        state["heating_active"] = heating == 0

    relay = point(RELAY_FLAG)
    if relay is not None:
        value = relay_is_open(relay)
        if value is not None:
            state["relay_open"] = value

    modulation = byte(HEATING_MODULATION_FLAG)
    if modulation is not None and modulation <= 100:
        state["heating_modulation"] = modulation

    dhw_state = byte(DHW_STATE_FLAG)
    if dhw_state in DHW_STATE_VALUES:
        state["dhw_active"] = DHW_STATE_VALUES[dhw_state]

    for flag, key in ((0x200E, "device_error_raw"), (0x200D, "error_info_raw")):
        raw = point(flag)
        if raw is not None:
            state[key] = f"0x{raw.hex().upper()}"

    return state


def decode_boiler_telemetry(packet: bytes) -> dict:
    """Decode source-mapped BoilerBean TLVs from response or push frames."""
    kind, fields = parse_packet(packet)
    if kind not in (3, 0x1004):
        raise ValueError("telemetry must be a response or push packet")
    boiler_id = fields.get(BOILER_ID_FLAG)
    if boiler_id is not None and boiler_id != BOILER_ID.to_bytes(4, "big"):
        raise ValueError("packet belongs to a different boiler")
    state = {}
    raw = fields.get(WINTER_SUMMER_MODE_FLAG)
    if raw is not None and len(raw) == 1 and raw[0] in (0, 1, 2):
        state["winter_summer_mode"] = raw[0]
    for flag, key in ((0x200E, "device_error_raw"), (0x200D, "error_info_raw")):
        raw = fields.get(flag)
        if raw is not None:
            state[key] = f"0x{raw.hex().upper()}"
    if RELAY_FLAG in fields:
        value = relay_is_open(fields[RELAY_FLAG])
        if value is not None:
            state["relay_open"] = value
    if HEATING_TARGET_FLAG in fields:
        value = target_temperature(fields[HEATING_TARGET_FLAG])
        if value is not None:
            state["target_temperature"] = value
            state["heating_water_target_temperature"] = value
    if HEATING_CURRENT_FLAG in fields and len(fields[HEATING_CURRENT_FLAG]) == 2:
        state["current_temperature"] = (
            int.from_bytes(fields[HEATING_CURRENT_FLAG], "big") / 10
        )
    raw = fields.get(WATER_PRESSURE_FLAG)
    if raw is not None:
        value = water_pressure(raw)
        if value is not None:
            state["water_pressure"] = value
    for flag, key in (
        (HEATING_DHW_CURRENT_FLAG, "dhw_current_temperature"),
        (HEATING_DHW_TARGET_FLAG, "dhw_target_temperature"),
    ):
        raw = fields.get(flag)
        if raw is not None:
            value = target_temperature(raw)
            if value is not None:
                state[key] = value
    raw = fields.get(HEATING_MODULATION_FLAG)
    if raw is not None:
        if len(raw) != 1 or raw[0] > 100:
            raise ValueError("invalid heating modulation percentage")
        state["heating_modulation"] = raw[0]
        state.setdefault("burner_active", raw[0] > 0)
    if HEATING_ACTIVE_FLAG in fields and len(fields[HEATING_ACTIVE_FLAG]) == 1:
        value = fields[HEATING_ACTIVE_FLAG][0]
        if value in (0, 1):
            state["heating_active"] = value == 0
    raw = fields.get(FLAME_STATUS_FLAG)
    if raw is not None and len(raw) == 1 and raw[0] in (0, 1):
        state["burner_active"] = raw[0] == 1
    if DHW_STATE_FLAG in fields:
        raw = fields[DHW_STATE_FLAG]
        if len(raw) == 1 and raw[0] in DHW_STATE_VALUES:
            state["dhw_active"] = DHW_STATE_VALUES[raw[0]]
    if not state:
        raise ValueError("response has no recognized boiler telemetry")
    return state

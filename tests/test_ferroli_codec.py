"""Standard-library codec checks with fixed vectors derived from source semantics."""

import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).parents[1] / "custom_components" / "ferroli_connect")
)
from codec import (
    decode_boiler_telemetry,
    parse_boiler_error,
    parse_boiler_points,
    parse_packet,
    parse_thermostat_points,
    parse_thermostat_program_data,
    parse_thermostat_program_points,
    parse_thermostat_program_response,
    query_packet,
    relay_command,
    relay_is_open,
    target_temperature,
    thermostat_manual_temperature_flag,
    thermostat_mode_command,
    thermostat_override_state_command,
    thermostat_override_temperature_command,
    thermostat_program_active_slot_at,
    thermostat_program_command,
    thermostat_program_query,
    thermostat_program_temperature_at,
    thermostat_program_temperature_command,
    thermostat_program_temperatures_command,
    thermostat_temperature_command,
)


def test_relay_vectors():
    # header(type=2, info=19, id=1, ver=1, wifi=0, appms=0, tz=12)
    prefix = bytes.fromhex("0002130101") + bytes(16) + bytes.fromhex("0c")
    assert relay_command(
        True, timestamp_ms=0, timezone_offset_hours=12
    ) == prefix + bytes.fromhex("202400045555aaaa2011000102")
    assert relay_command(
        False, timestamp_ms=0, timezone_offset_hours=12
    ) == prefix + bytes.fromhex("202400045555aaaa2011000101")


def test_query_packet_vector():
    # Full BoilerActivity.initData() APK chain; type 1 query includes duplicate
    # 0x200B TLVs for heating target and max setting, both encoded as zero.
    packet = query_packet(msg_id=7, timestamp_ms=0, timezone_offset_hours=12)
    assert packet == bytes.fromhex(
        "0001130701" + "00" * 16 + "0c"
        "200000020000"
        "200b00020000"
        "2007000100"
        "2008000100"
        "200b00020000"
        "200200020000"
        "200300020000"
        "2009000100"
        "200a000100"
        "2022000101"
        "2018000100"
        "201b000101"
        "201a000100"
        "2020000101"
        "200e000100"
        "200d000100"
        "201c000100"
        "201e000100"
        "201d000100"
        "200f000100"
        "2019000100"
        "2023000100"
        "202700020000"
        "202800020000"
        "200c00020000"
        "2025000100"
        "202600020000"
        "2004000100"
        "202400045555aaaa"
    )
    assert int.from_bytes(packet[:2], "big") == 1
    assert packet.count(bytes.fromhex("200b00020000")) == 2


def test_malformed_tlvs_and_ranges():
    for malformed in (
        b"",
        bytes.fromhex("0002130101") + bytes(16),
        bytes.fromhex("0002130101") + bytes(16) + bytes.fromhex("0c20000002ff"),
    ):
        try:
            parse_packet(malformed)
        except ValueError:
            pass
        else:
            raise AssertionError("malformed packet accepted")


def test_info_length_controls_tlv_offset():
    standard = relay_command(True, timestamp_ms=0, timezone_offset_hours=12)
    extended = standard[:2] + bytes((20,)) + standard[3:22] + b"\x00" + standard[22:]
    assert parse_packet(extended)[1][0x2011] == b"\x02"


def test_binary_telemetry_vector():
    response = bytes.fromhex(
        "0003130101" + "00" * 16 + "0c"
        "202400045555aaaa2011000102"
        "200b00020226"
        "2000000201f4"
        "200800011e2007000155"
    )
    assert decode_boiler_telemetry(response) == {
        "relay_open": True,
        "target_temperature": 55.0,
        "heating_water_target_temperature": 55.0,
        "current_temperature": 50,
    }
    try:
        decode_boiler_telemetry(response[:1] + b"\x02" + response[2:])
    except ValueError:
        pass
    else:
        raise AssertionError("control packet accepted as telemetry")


def test_boiler_winter_summer_mode_mqtt_values_and_validation():
    header = bytes.fromhex("0003130101") + bytes(16) + b"\x0c"
    for mode in (0, 1, 2):
        response = header + bytes.fromhex("20180001") + bytes((mode,))
        assert decode_boiler_telemetry(response) == {"winter_summer_mode": mode}

    pressure = bytes.fromhex("2019000112")
    for payload in (b"\x03", b"", b"\x01\x00"):
        response = (
            header
            + bytes.fromhex("2018")
            + len(payload).to_bytes(2, "big")
            + payload
            + pressure
        )
        assert "winter_summer_mode" not in decode_boiler_telemetry(response)


def test_boiler_error_tlvs_are_exposed_without_decoding():
    response = (
        bytes.fromhex("0003130101")
        + bytes(16)
        + b"\x0c"
        + bytes.fromhex("200e0001ff200d00020102")
    )
    state = decode_boiler_telemetry(response)
    assert state["device_error_raw"] == "0xFF"
    assert state["error_info_raw"] == "0x0102"


def test_unsolicited_telemetry_4100_vectors():
    heating = bytes.fromhex(
        "1004130764000001a1dfdab1f0000001a1dfd86ae318200000020127202400045555aaaa"
    )
    dhw = bytes.fromhex(
        "1004130364000001a1dfd8dd30000001a1dfd86ae31a20020002011d202400045555aaaa"
    )
    relay = bytes.fromhex(
        "1004130964000001a1dfdac960000001a1dfd86ae3182011000101202400045555aaaa"
    )
    modulation = bytes.fromhex(
        "1004130f64000001a2198920f8000001a2198824c81b2"
        "0000002021e2002000201af202300011e202400045555aaaa"
    )

    assert decode_boiler_telemetry(heating)["current_temperature"] == 29.5
    assert decode_boiler_telemetry(dhw)["dhw_current_temperature"] == 28.5
    assert decode_boiler_telemetry(relay)["relay_open"] is False
    assert decode_boiler_telemetry(modulation)["heating_modulation"] == 30

    thermostat_push = bytes.fromhex(
        "1004130764000001a1dfdab1f0000001a1dfd86ae311700000020127202400045555aaaa"
    )
    try:
        decode_boiler_telemetry(thermostat_push)
    except ValueError:
        pass
    else:
        raise AssertionError("non-boiler 4100 push accepted as telemetry")


def test_heating_active_flag_values_and_validation():
    def response(payload):
        return (
            bytes.fromhex("0003130101")
            + bytes(16)
            + bytes.fromhex("0c")
            + bytes.fromhex("20200001")
            + payload
        )

    assert decode_boiler_telemetry(response(b"\x00"))["heating_active"] is True
    assert decode_boiler_telemetry(response(b"\x01"))["heating_active"] is False
    for payload in (b"\x02", b"", b"\x00\x01"):
        try:
            decode_boiler_telemetry(response(payload))
        except ValueError:
            pass
        else:
            raise AssertionError("invalid heating-active flag accepted")


def test_heating_active_reporter_vectors():
    heating_on = bytes.fromhex(
        "1004131664000001a1fefe2170000001a1fefd1f6d12"
        "0017000400ffff00100900010020140001022020000100"
        "202400045555aaaa"
    )
    heating_off = bytes.fromhex(
        "1004131564000001a1feffdec0000001a1fefd1f6d12"
        "0017000400ffff00100900010420000002024720020002"
        "01ec201100010120140001082020000101202400045555aaaa"
    )

    assert decode_boiler_telemetry(heating_on)["heating_active"] is True
    assert decode_boiler_telemetry(heating_off)["heating_active"] is False


def test_heating_and_dhw_water_temperatures_preserve_tenths():
    response = bytes.fromhex(
        "0003130101" + "00" * 16 + "0c"
        "2000000201fe"  # heating water: 51.0 C
        "200b000200d7"  # heating target: 21.5 C
        "20020002019c"  # DHW water: 41.2 C
        "2003000200b9"  # DHW target: 18.5 C
    )
    state = decode_boiler_telemetry(response)
    assert state["current_temperature"] == 51.0
    assert state["target_temperature"] == 21.5
    assert state["dhw_current_temperature"] == 41.2
    assert state["dhw_target_temperature"] == 18.5
    for flag in (0x2000, 0x2002, 0x2003):
        malformed = (
            bytes.fromhex("0003130101")
            + bytes(16)
            + b"\x0c"
            + flag.to_bytes(2, "big")
            + b"\x00\x01\x01"
        )
        try:
            decode_boiler_telemetry(malformed)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid-length water TLV accepted")


def test_mqtt_water_pressure_uses_documented_point_and_scale():
    response = (
        bytes.fromhex("0003130101") + bytes(16) + b"\x0c" + bytes.fromhex("2019000112")
    )
    assert decode_boiler_telemetry(response)["water_pressure"] == 1.8


def test_heating_modulation_percentage_vectors():
    response = (
        bytes.fromhex("0003130101") + bytes(16) + b"\x0c" + bytes.fromhex("202300011e")
    )
    assert decode_boiler_telemetry(response)["heating_modulation"] == 30
    for payload in (b"", b"\x01\x02", b"\x65"):
        malformed = (
            bytes.fromhex("0003130101")
            + bytes(16)
            + b"\x0c"
            + bytes.fromhex("2023")
            + len(payload).to_bytes(2, "big")
            + payload
        )
        try:
            decode_boiler_telemetry(malformed)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid heating modulation accepted")


def test_rest_boiler_points_hex_vectors():
    state = parse_boiler_points(
        {
            "2000": "01FE",
            "2002": "019C",
            "2003": "00B9",
            "200B": "00D7",
            "2019": "12",
            "2014": "0C",
            "2018": "01",
            "201A": "01",
            "2020": "00",
            "2023": "1E",
            "2026": "0000",
            "200E": "FF",
            "200D": "0102",
        }
    )
    assert state == {
        "current_temperature": 51.0,
        "dhw_current_temperature": 41.2,
        "dhw_target_temperature": 18.5,
        "target_temperature": 21.5,
        "heating_water_target_temperature": 21.5,
        "water_pressure": 1.8,
        "winter_summer_mode": 1,
        "burner_active": True,
        "heating_active": True,
        "heating_modulation": 30,
        "dhw_active": True,
        "device_error_raw": "0xFF",
        "error_info_raw": "0x0102",
    }
    assert (
        parse_boiler_points(
            {
                "2000": "xyz!",
                "200B": "00",
                "2019": "0001",
                "2018": "03",
                "201A": "02",
                "2020": "02",
                "2023": "65",
                "2026": "00",
            }
        )
        == {}
    )
    assert parse_boiler_points({"2014": "00", "2026": "0001"}) == {
        "dhw_active": False,
    }
    assert parse_boiler_points({"2014": "0C", "2026": "0000"}) == {
        "dhw_active": True,
    }
    assert parse_boiler_points({"2014": "0A"}) == {"dhw_active": False}
    state = {"dhw_active": False}
    state.update(parse_boiler_points({"2014": "0D"}))
    assert state["dhw_active"] is False
    assert parse_boiler_points({"2014": "0D"}) == {}
    nested = parse_boiler_points(
        {
            "points": {"2000": "01F4", "2019": "12"},
            "extra": {"ignored": True},
        }
    )
    assert nested == {
        "current_temperature": 50.0,
        "water_pressure": 1.8,
    }


def test_boiler_error_code_uses_error_code_and_error_info_bit():
    assert parse_boiler_error("0x01", "0x02") == {
        "code": 1,
        "type": 1,
        "display": "A01",
    }
    assert parse_boiler_error("0x01", "0x00") == {
        "code": 1,
        "type": 0,
        "display": "F01",
    }
    assert parse_boiler_error("0x00", "0x02") == {
        "code": 0,
        "type": None,
        "display": "0",
    }
    assert parse_boiler_error("0xFF", "0x00")["display"] == "F255"
    assert parse_boiler_error("0x01", None)["display"] is None
    assert parse_boiler_error("0xGG", "0x02") is None


def test_burner_status_prefers_flame_flag_and_falls_back_to_modulation():
    def response(*fields):
        return (
            bytes.fromhex("0003130101")
            + bytes(16)
            + b"\x0c"
            + b"".join(
                flag.to_bytes(2, "big") + len(value).to_bytes(2, "big") + value
                for flag, value in fields
            )
        )

    assert (
        decode_boiler_telemetry(response((0x201A, b"\x01"), (0x2023, b"\x00")))[
            "burner_active"
        ]
        is True
    )
    assert (
        decode_boiler_telemetry(response((0x201A, b"\x00"), (0x2023, b"\x32")))[
            "burner_active"
        ]
        is False
    )
    assert (
        decode_boiler_telemetry(response((0x2023, b"\x00")))["burner_active"] is False
    )
    assert decode_boiler_telemetry(response((0x2023, b"\x32")))["burner_active"] is True


def test_dhw_activity_uses_2014_state_and_ignores_water_rate():
    def response(dhw_state, rate):
        return (
            bytes.fromhex("0003130101")
            + bytes(16)
            + b"\x0c"
            + bytes.fromhex("2000000201902014")
            + b"\x00\x01"
            + bytes((dhw_state,))
            + bytes.fromhex("2026")
            + len(rate).to_bytes(2, "big")
            + rate
        )

    assert decode_boiler_telemetry(response(0x00, b"\x00\x01"))["dhw_active"] is False
    assert decode_boiler_telemetry(response(0x0C, b"\x00\x00"))["dhw_active"] is True
    assert decode_boiler_telemetry(response(0x0A, b"\x00\x01"))["dhw_active"] is False
    unknown_state = decode_boiler_telemetry(response(0x0D, b"\x00\x01"))
    assert "dhw_active" not in unknown_state


def test_thermostat_point_hex_vectors_and_invalid_values():
    assert parse_thermostat_points({"1000": "010a", "1001": "00d7"}) == {
        "room_temperature": 26.6,
        "room_base_target_temperature": 21.5,
    }
    assert parse_thermostat_points({"1000": "0000", "1001": "0064"}) == {
        "room_temperature": 0.0,
        "room_base_target_temperature": 10.0,
    }
    assert parse_thermostat_points({"1000": "xyz!", "1001": "00"}) == {}
    assert parse_thermostat_points({"1000": "0 01"}) == {}
    assert parse_thermostat_points({"1000": "03e9"}) == {}
    assert parse_thermostat_points(None) == {}
    assert parse_thermostat_points(
        {"1006": "002d", "1005": "00c8", "1004": "00dc"}
    ) == {
        "program_temperature_t1": 4.5,
        "program_temperature_t2": 20.0,
        "program_temperature_t3": 22.0,
    }
    assert parse_thermostat_points(
        {"points": {"0x1006": "0032", "1005": "00c8", "1004": "00dc"}}
    ) == {
        "program_temperature_t1": 5.0,
        "program_temperature_t2": 20.0,
        "program_temperature_t3": 22.0,
    }
    comfort_economy_below_sdk_threshold = parse_thermostat_points(
        {"1006": "0000", "1005": "0028", "1004": "00dc"}
    )
    assert comfort_economy_below_sdk_threshold == {
        "program_temperature_t1": 0.0,
        "program_temperature_t3": 22.0,
    }
    assert (
        parse_thermostat_points({"1006": "0168", "1005": "0168", "1004": "0168"}) == {}
    )
    manual = parse_thermostat_points({"100F": "01", "1010": "00d7", "1001": "0078"})
    assert manual["room_manual_target_temperature"] == 21.5
    assert manual["room_base_target_temperature"] == 12.0
    standby = parse_thermostat_points(
        {
            "1000": "010a",
            "1001": "0078",
            "100F": "04",
            "1010": "00d2",
            "1016": "00",
            "1017": "00d7",
        }
    )
    assert standby["room_override_target_temperature"] == 21.5
    assert standby["room_override_active"] is False
    assert "room_target_temperature" not in standby
    assert "room_override_target_temperature" not in parse_thermostat_points(
        {"1017": "bad!"}
    )
    assert "room_target_temperature" not in parse_thermostat_points(
        {"100F": "04", "1016": "01", "1017": "00d7"}
    )
    assert "room_target_temperature" not in parse_thermostat_points(
        {"100F": "01", "1010": "bad!"}
    )


def test_thermostat_firmware_profiles_and_unknown_fallback():
    legacy = {"child_devices": [{"version": "0000002e"}]}
    alternate = {"child_devices": [{"version": "0000001f"}]}
    unknown = {"child_devices": [{"version": "future"}]}
    assert thermostat_manual_temperature_flag(legacy) == 0x1010
    assert thermostat_manual_temperature_flag(alternate) == 0x1004
    assert thermostat_manual_temperature_flag(unknown) == 0x1010
    multiple = {
        "child_devices": [
            {"sdid": "one", "version": "0000002e"},
            {"sdid": "two", "version": "0000001f"},
        ]
    }
    assert (
        thermostat_manual_temperature_flag(multiple, multiple["child_devices"][0])
        == 0x1010
    )
    assert (
        thermostat_manual_temperature_flag(multiple, multiple["child_devices"][1])
        == 0x1004
    )
    assert (
        parse_thermostat_points(
            {"100F": "01", "1004": "00d2", "1001": "0078"}, manual_temp_flag=0x1004
        )["room_manual_target_temperature"]
        == 21.0
    )


def test_room_thermostat_control_vectors_and_validation():
    prefix = bytes.fromhex("0002130101") + bytes(16) + bytes.fromhex("0c")
    assert thermostat_temperature_command(
        "1234abcd", 21.5, timestamp_ms=0
    ) == prefix + bytes.fromhex(
        "1010000200d7001700041234abcd"
    )  # SDK ThermostatID2 flag is decimal 23.
    assert thermostat_temperature_command(
        "1234abcd", 21.5, manual_temp_flag=0x1004, timestamp_ms=0
    ) == prefix + bytes.fromhex("1004000200d7001700041234abcd")
    assert thermostat_override_temperature_command(
        "1234abcd", 21.5, timestamp_ms=0
    ) == prefix + bytes.fromhex("1017000200d7001700041234abcd")
    assert thermostat_override_state_command(
        "1234abcd", True, timestamp_ms=0
    ) == prefix + bytes.fromhex("1016000101001700041234abcd")
    for value in (4.9, 35.1, float("nan"), float("inf"), 21.55):
        try:
            thermostat_temperature_command("1234abcd", value, timestamp_ms=0)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid thermostat target accepted")
    assert thermostat_mode_command(
        "1234abcd", 1, timestamp_ms=0
    ) == prefix + bytes.fromhex("100f000101001700041234abcd")
    assert thermostat_mode_command(
        "1234abcd", 0, timestamp_ms=0
    ) == prefix + bytes.fromhex("100f000100001700041234abcd")
    assert thermostat_mode_command(
        "1234abcd", 4, timestamp_ms=0
    ) == prefix + bytes.fromhex("100f000104001700041234abcd")
    assert thermostat_mode_command(
        "1234abcd", 2, timestamp_ms=0
    ) == prefix + bytes.fromhex("100f000102001700041234abcd")
    for mode in (3, 5, True):
        try:
            thermostat_mode_command("1234abcd", mode, timestamp_ms=0)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid thermostat mode accepted")


def test_thermostat_program_packet_vector():
    slots = [0] * 48
    slots[0:4] = [1, 2, 0, 1]
    slots[46:48] = [2, 1]
    prefix = bytes.fromhex("0002130701") + bytes(16) + bytes.fromhex("0c")
    expected_program = bytes.fromhex("21" + "00" * 21 + "01" + "12" + "18" + "00")
    assert parse_thermostat_program_data(expected_program) == slots
    packet = thermostat_program_command(
        "1234abcd", {0: slots}, msg_id=7, timestamp_ms=0, timezone_offset_hours=12
    )
    assert (
        packet == prefix + bytes.fromhex("001700041234abcd101d001a") + expected_program
    )
    assert len(packet) == 60

    malformed_programs = (
        expected_program[:-1],
        expected_program + b"\x00",
        expected_program[:24] + b"\x17\x00",
        expected_program[:25] + b"\x01",
        expected_program[:23] + b"\xf2" + expected_program[24:],
    )
    for malformed in malformed_programs:
        try:
            parse_thermostat_program_data(malformed)
        except ValueError:
            pass
        else:
            raise AssertionError("malformed thermostat Program payload accepted")


def test_thermostat_rest_program_points_decode_available_days():
    flags = ("101D", "0x101e", "101F", "1020", "1021", "1022", "1023")
    points = {}
    expected = {}
    for day, flag in enumerate(flags):
        band = day % 3
        if day == 3:
            continue
        points[flag] = (
            "not-hex" if day == 5 else bytes([band * 0x11] * 24 + [0x18, 0]).hex()
        )
        if day != 5:
            expected[day] = [band] * 48

    assert parse_thermostat_program_points({"points": points}) == expected


def test_thermostat_program_query_and_response_vectors():
    query = thermostat_program_query(
        "1234abcd", 0, msg_id=7, timestamp_ms=0, timezone_offset_hours=12
    )
    expected = (
        bytes.fromhex("0001130701")
        + bytes(16)
        + bytes.fromhex("0c")
        + bytes.fromhex("001700041234abcd")
        + bytes.fromhex("101d001a")
        + bytes(24)
        + bytes.fromhex("1800")
        + bytes.fromhex("0005000101")
        + bytes.fromhex("0006000100")
    )
    assert query == expected
    assert len(query) == 70

    slots = [index % 3 for index in range(48)]
    response = thermostat_program_command(
        "1234abcd", {0: slots}, msg_id=3, timestamp_ms=0
    )
    assert parse_thermostat_program_response(response, 0) == slots
    for day in (True, -1, 7):
        try:
            thermostat_program_query("1234abcd", day, timestamp_ms=0)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid query day accepted: {day!r}")
    try:
        parse_thermostat_program_response(response, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("response without the requested day was accepted")


def test_thermostat_program_command_validates_days_and_slots():
    valid_day = [0] * 48
    valid_day[0] = 2
    packet = thermostat_program_command(
        "1234abcd", {1: valid_day, 0: valid_day}, msg_id=1, timestamp_ms=0
    )
    assert packet.index(bytes.fromhex("101d001a")) < packet.index(
        bytes.fromhex("101e001a")
    )

    invalid_programs = (
        {},
        {-1: valid_day},
        {7: valid_day},
        {True: valid_day},
        {0: valid_day[:-1]},
        {0: [0] * 47 + [3]},
        {0: [0] * 47 + [True]},
        {0: "0" * 48},
    )
    for programs in invalid_programs:
        try:
            thermostat_program_command("1234abcd", programs, timestamp_ms=0)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid thermostat program accepted: {programs!r}")

    try:
        thermostat_program_command("invalid", {0: valid_day}, timestamp_ms=0)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid thermostat ID accepted")


def test_thermostat_program_temperature_command_vectors_and_validation():
    prefix = bytes.fromhex("0002130101") + bytes(16) + bytes.fromhex("0c")
    expected_messages = (
        "001700041234abcd1006000200d7",
        "001700041234abcd1005000200d7",
        "001700041234abcd1004000200d7",
    )
    for band, expected in enumerate(expected_messages):
        assert thermostat_program_temperature_command(
            "1234abcd", band, 21.5, timestamp_ms=0
        ) == prefix + bytes.fromhex(expected)

    for band in (-1, 3, 1.0, True):
        try:
            thermostat_program_temperature_command(
                "1234abcd", band, 21.5, timestamp_ms=0
            )
        except ValueError:
            pass
        else:
            raise AssertionError("invalid thermostat temperature band accepted")

    for value in (4.9, 35.1, 21.1, 21.55, float("nan"), float("inf"), True):
        try:
            thermostat_program_temperature_command("1234abcd", 0, value, timestamp_ms=0)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid thermostat program temperature accepted")


def test_thermostat_program_temperatures_command_matches_sdk_vector():
    prefix = bytes.fromhex("0002130101") + bytes(16) + bytes.fromhex("0c")
    packet = thermostat_program_temperatures_command(
        "1234abcd", (20.5, 21.1, 23.5), changed_band=0, timestamp_ms=0
    )
    assert packet == prefix + bytes.fromhex(
        "001700041234abcd1004000200eb1005000200d31006000200cd"
    )

    for changed_band in (-1, 3, 1.0, True):
        try:
            thermostat_program_temperatures_command(
                "1234abcd",
                (20.5, 21.0, 23.5),
                changed_band=changed_band,
                timestamp_ms=0,
            )
        except ValueError:
            pass
        else:
            raise AssertionError("invalid changed thermostat band accepted")

    try:
        thermostat_program_temperatures_command(
            "1234abcd", (20.1, 21.0, 23.5), changed_band=0, timestamp_ms=0
        )
    except ValueError:
        pass
    else:
        raise AssertionError("changed thermostat temperature accepted at 0.1 °C")


def test_thermostat_program_temperature_at_local_time():
    sunday = [0] * 48
    sunday[1] = 1
    sunday[2] = 2
    programs = {0: sunday}
    temperatures = (5.0, 20.0, 23.5)
    assert thermostat_program_active_slot_at(
        programs, datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)
    ) == (0, 0, 0)
    assert thermostat_program_active_slot_at(
        programs, datetime(2026, 12, 20, 0, 30, tzinfo=timezone.utc)
    ) == (0, 1, 1)
    assert thermostat_program_active_slot_at(
        programs, datetime(2026, 12, 20, 1, 0, tzinfo=timezone.utc)
    ) == (0, 2, 2)
    assert (
        thermostat_program_active_slot_at(
            programs, datetime(2026, 12, 21, 0, 0, tzinfo=timezone.utc)
        )
        is None
    )
    assert (
        thermostat_program_temperature_at(
            programs, temperatures, datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)
        )
        == 5.0
    )
    assert (
        thermostat_program_temperature_at(
            programs, temperatures, datetime(2026, 12, 20, 0, 30, tzinfo=timezone.utc)
        )
        == 20.0
    )
    assert (
        thermostat_program_temperature_at(
            programs, temperatures, datetime(2026, 12, 20, 1, 0, tzinfo=timezone.utc)
        )
        == 23.5
    )
    assert (
        thermostat_program_temperature_at(
            programs, temperatures, datetime(2026, 12, 21, 0, 0, tzinfo=timezone.utc)
        )
        is None
    )
    assert (
        thermostat_program_temperature_at(
            programs, None, datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)
        )
        is None
    )
    assert (
        thermostat_program_temperature_at(
            programs,
            (4.5, 4.1, 22.0),
            datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc),
        )
        == 4.5
    )
    sunday[1] = 1
    assert (
        thermostat_program_temperature_at(
            programs,
            (4.5, 4.1, 22.0),
            datetime(2026, 12, 20, 0, 30, tzinfo=timezone.utc),
        )
        == 4.1
    )

    invalid_inputs = (
        (programs, temperatures, datetime(2026, 12, 20, 0, 0)),
        (programs, (5.0, 20.0), datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc)),
        (
            programs,
            (5.0, 20.05, 23.5),
            datetime(2026, 12, 20, 0, 0, tzinfo=timezone.utc),
        ),
    )
    for candidate_programs, candidate_temperatures, local_time in invalid_inputs:
        try:
            thermostat_program_temperature_at(
                candidate_programs, candidate_temperatures, local_time
            )
        except ValueError:
            pass
        else:
            raise AssertionError("invalid schedule forecast inputs accepted")


def test_thermostat_parser_maps_programming_and_vacation_modes():
    programming = parse_thermostat_points({"100F": "00", "1016": "01", "1017": "00d7"})
    assert programming["room_mode"] == 0
    assert programming["room_override_active"] is True
    assert "room_target_temperature" not in programming
    assert programming["room_override_target_temperature"] == 21.5
    assert parse_thermostat_points({"100F": "02"})["room_mode"] == 2
    unknown_mode = parse_thermostat_points({"100F": "03", "1016": "01", "1017": "00d7"})
    assert "room_mode" not in unknown_mode
    assert "room_target_temperature" not in unknown_mode
    assert unknown_mode["room_override_target_temperature"] == 21.5
    assert "room_mode" not in parse_thermostat_points({"100F": "05"})


if __name__ == "__main__":
    test_relay_vectors()
    test_query_packet_vector()
    test_malformed_tlvs_and_ranges()
    test_info_length_controls_tlv_offset()
    test_binary_telemetry_vector()
    test_heating_active_flag_values_and_validation()
    test_heating_modulation_percentage_vectors()
    test_burner_status_prefers_flame_flag_and_falls_back_to_modulation()
    test_dhw_activity_uses_2014_state_and_ignores_water_rate()
    test_heating_and_dhw_water_temperatures_preserve_tenths()
    test_thermostat_point_hex_vectors_and_invalid_values()
    test_rest_boiler_points_hex_vectors()
    test_thermostat_program_packet_vector()
    test_thermostat_rest_program_points_decode_available_days()
    test_thermostat_program_query_and_response_vectors()
    test_thermostat_program_command_validates_days_and_slots()
    test_thermostat_program_temperature_command_vectors_and_validation()
    test_thermostat_program_temperatures_command_matches_sdk_vector()
    test_thermostat_program_temperature_at_local_time()

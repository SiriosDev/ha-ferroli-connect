# Technical reference

This document describes implementation and protocol details for contributors
and advanced users. For installation and day-to-day use, see the
[user guide](../README.md).

## Architecture

The integration authenticates through the Ferroli Connect cloud API and
creates one runtime for each Home Assistant config entry. Boiler telemetry is
received over MQTT with TLS; boiler and thermostat points are also polled over
HTTPS. MQTT broker credentials and topic templates come from the cloud
configuration. Required device identifiers and topic templates are validated;
the integration does not infer missing values.

The selected gateway slug, gateway device code, and thermostat child `sdid`
serve different API and MQTT purposes. Do not substitute the boiler serial,
MAC address, or Wi-Fi box identifiers for them.

## Entities and state

- The climate entity reports each thermostat's room temperature, effective
  target, and supported mode/preset. Thermostat target and mode writes are
  opt-in and update the displayed mode or target after publication. A command
  triggers one additional refresh for that thermostat after 10 seconds; later
  device values replace the local update, and the service does not wait for
  the refresh response.
- Boiler heating-water and DHW target number entities are separately
  opt-in. Supported ranges are 25–85 °C and 30–65 °C respectively, in
  integer-degree steps. Published targets are shown immediately; later MQTT
  telemetry or REST polling replaces them with the reported device value.
- Schedule temperature entities (T1/T2/T3) are opt-in and support 5.0–35.0 °C
  in 0.5 °C steps. Their device values are read through REST point polling.
  After a successful publish, the session-local value is shown as
  sent/unconfirmed until a valid device readback replaces it; unread bands
  retain their sent value. The shadow is lost on reload.
- Daily thermostat schedules are decoded from valid REST point responses.
  Returned days are merged into an in-memory cache; missing or malformed days
  are not synthesized. The calculated scheduled-temperature sensor is
  available only when all seven days and all three band temperatures are
  known.
- Diagnostic metadata entities may be disabled by default. Boiler water
  pressure is optional and may be enabled in the entity registry.

The thermostat exposes Home Assistant Heat/Off modes and Manual, Vacation, and
Schedule presets. Unknown or unsupported device states are not mapped to
invented modes. DHW activity, error codes, and other point interpretations
must follow the parser and tests rather than assumptions based on names.

## Weekly schedule behavior

A schedule contains seven days, Sunday first, with 48 half-hour slots per day.
The integration UI and Home Assistant services use `1` for T1/Frost, `2` for
T2/Economy, and `3` for T3/Comfort. The wire values are `0`, `1`, and `2`.
T1/T2/T3 temperatures are separate values and are not encoded in the daily
slot list.

The custom editor and dashboard card read schedule state from the available
schedule sensor. A local draft defaults to T2/Economy for all slots, but is not
sent unless the user submits it. The editor displays only days actually
returned; sending a complete week is unavailable until all seven days are
present.

Daily schedules and T1/T2/T3 temperatures are also read through regular REST
point polling. A successful MQTT publication only confirms that the packet was
sent, not that the thermostat saved or applied the change. Full-week sends and
T1/T2/T3 writes update session-local shadows for immediate display. Valid
device readback replaces the shadow for returned days or temperature bands;
missing values retain their sent state. These shadows are lost on reload. To
check a schedule change, compare a fresh device readback from polling or an
explicit day query against all 48 submitted slots; QoS 1 delivery is not
application-level confirmation.

When schedule sending is enabled, these services are registered:

- `ferroli_connect.read_schedule` reads a selected day or queries all
  seven days sequentially. Results contain only received days; missing or
  invalid replies are reported as errors.
- `ferroli_connect.set_schedule` sends a full week of seven 48-slot
  lists.
- `ferroli_connect.set_schedule_slot` changes a selected half-hour slot or
  inclusive range, using a valid cached day or querying it before sending.

## Protocol and support boundaries

Protocol behavior is based on inspection of Ferroli Connect Android app
version 1.5.3 and is not proof of compatibility with every device firmware.
The integration uses cloud-provided MQTT configuration and the Topband cloud
API. It does not configure a local broker.

Weekly schedule messages use day flags `0x101D`–`0x1023` (Sunday–Saturday).
Each Program payload is 26 bytes: 24 packed slot bytes, a length byte of 24,
and a type byte of 0. Two slot nibbles are stored per byte in reverse byte
order; invalid values are rejected. The message packet has a 22-byte header.
Thermostat ID and Program messages are separate; query framing differs from
the save flow. The encoder and focused vectors in `codec.py` tests are the
source of truth for exact framing.

Other support boundaries:

- Thermostat control and boiler setpoints require explicit, separate opt-ins.
  Do not treat schedule sends as verified writes.
- Boiler relay/master-relay control is not implemented.
- No alarm-history endpoint has been established.
- DHW activity is based on tested point `2014` values: `00` and `0A` inactive,
  `0C` active. Unknown values are not coerced into a state.
- Error-code catalogues are informational. Selecting a catalogue or
  confirming a Home Assistant repair does not communicate with or repair the
  boiler.

## Validation

The offline test suite does not require Ferroli credentials, Home Assistant,
or cloud/MQTT access. From the repository root:

```bash
python3 -m compileall -q custom_components tests
python3 tests/test_ferroli_codec.py
uv tool run pytest tests/test_ferroli_connect.py
node --test tests/test_ferroli_weekly_schedule_ui.cjs
```

In Windows PowerShell, configure UTF-8 and the repository import path before
running pytest:

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "."
uv tool run pytest tests/test_ferroli_connect.py
```

Never include passwords, access tokens, or MQTT credentials in logs, test
fixtures, or documentation.

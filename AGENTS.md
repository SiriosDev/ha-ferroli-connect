# Project knowledge for coding agents

## Project overview

This repository contains an unofficial Home Assistant custom integration for
Ferroli Connect. It authenticates with the Ferroli cloud, reads room and boiler
telemetry, and exposes Home Assistant entities. Consult [README.md](README.md)
for user-facing setup, entity behaviour, supported modes, protocol evidence,
and troubleshooting; keep it in sync when a change affects those topics.

`riassunto_da_chat.md` contains useful historical reverse-engineering notes
about the Android app and Topband protocol. Treat it as background, not as the
current specification: it predates MQTT support and verified controls. When
notes conflict, the current implementation and its tests are authoritative,
followed by the README. Do not copy unverified assumptions or old TODOs forward.

## Repository map

- `custom_components/ferroli_connect/api.py`: asynchronous HTTPS client for
  login, token refresh, device discovery, MQTT configuration, and REST points.
- `custom_components/ferroli_connect/runtime.py`: per-config-entry runtime;
  manages MQTT reconnects, REST polling, shared state, and control readback.
- `custom_components/ferroli_connect/codec.py`: packet/TLV encoding and
  decoding, point parsing, and validation for boiler and thermostat data.
- `custom_components/ferroli_connect/__init__.py`: config-entry lifecycle,
  runtime setup/teardown, platform forwarding, and guarded legacy cleanup.
- `custom_components/ferroli_connect/config_flow.py`: account/device setup,
  reauthentication, and integration options.
- `climate.py`, `number.py`, `sensor.py`, and `binary_sensor.py`: Home Assistant
  entities. `device_info.py` provides shared device metadata.
- `const.py`, `strings.json`, `translations/`, and `icons.json`: integration
  constants and Home Assistant UI metadata/translations.
- `error_codes/`: model-specific error-code references and catalogue data.
- `tests/`: offline codec checks and integration/entity contract tests.

## Data flow

1. The config flow authenticates the account, lists devices, and stores the
   selected device metadata and access token in the config entry. The password
   is not stored.
2. Setup creates one `FerroliRuntime` per config entry. It validates required
   device identifiers and cloud-provided MQTT topic templates rather than
   guessing missing values.
3. Boiler telemetry is primarily received over TLS MQTT. REST polling provides
   boiler points and metadata, and HTTPS polling reads thermostat points.
   Runtime updates are distributed to entities through Home Assistant's
   dispatcher.
4. `codec.py` is the shared boundary for interpreting incoming values and
   constructing wire commands; entity modules should use it rather than
   reimplementing protocol details.

## Reverse-engineering notes

- Keep device identifiers distinct: the selected gateway `slug` is used for
  boiler info/points requests; `device_code` identifies the gateway in MQTT
  topics and thermostat point requests; a thermostat child's `sdid` identifies
  that child. Do not substitute `wifi_box_code`, `wifi_box_slug`, boiler serial
  (`sn`), or MAC address for these identifiers without evidence from the
  current API contract.
- Boiler point keys are hexadecimal protocol identifiers. The codec and tests
  define the supported conversions and validation; do not infer units,
  semantics, or behaviour for undocumented points from names alone.
- The error display uses raw `deviceError` (`200E`) and `ErrorInfo` (`200D`);
  the displayed A/F prefix is derived from bit 1 of `ErrorInfo`. DHW activity
  is based on point `2014` (`00`/`0A` inactive, `0C` active); unknown values
  should not be coerced into a state.
- The Android app's alarm-record screen did not establish a working history
  endpoint. Do not invent an alarm-history API or entity without new evidence.
- The historical notes describe several points as unknown that have since been
  implemented and tested, including MQTT telemetry and opt-in setpoint/mode
  controls. Use the README and current tests to determine what is supported.

## Behaviour and safety invariants

- All controls are opt-in and disabled by default. Keep thermostat control and
  boiler setpoint control separately gated by their existing config/options
  flags.
- Never report a successful write optimistically. Thermostat commands require
  REST readback; boiler setpoint writes require matching MQTT telemetry. A
  missing or mismatched confirmation must remain an explicit failure.
- Validate current state and supported values before publishing. Preserve the
  supported temperature ranges, units, firmware-specific thermostat point
  selection, and unsupported-mode handling documented in the README and tested
  in `codec.py` tests.
- Do not add boiler relay/master-relay control or claim unverified protocol
  behaviour. Do not infer missing device identifiers or MQTT topics.
- Keep credentials and tokens out of logs, fixtures, and documentation. Log
  useful error context without logging sensitive request/response data.
- Preserve safe cleanup behaviour: only remove a legacy device when every
  ownership/name/entity guard succeeds.

## Tests and validation

The test suite is designed to run offline without Home Assistant or cloud/MQTT
access. From the repository root, run the focused checks documented in the
README:

```bash
python3 -m compileall -q custom_components tests
python3 tests/test_ferroli_codec.py
uv tool run pytest tests/test_ferroli_connect.py
```

Run pytest through `uv tool run`; do not invoke it as `python -m pytest` or
install it with base `pip`.
On Windows PowerShell, set UTF-8 mode and the repository import path before
running pytest:

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "."
uv tool run pytest tests/test_ferroli_connect.py
```

`PYTHONUTF8` prevents the system's default Windows code page from failing to
read UTF-8 source files; `PYTHONPATH` makes the repository's namespace-package
imports available to the tests.
Add focused offline tests for protocol parsing, validation, entity contracts,
or control gating/readback when changing those behaviours. Do not make unit
tests depend on real Ferroli credentials or cloud services.

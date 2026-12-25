# Project knowledge for coding agents

## Project overview

This repository contains an unofficial Home Assistant custom integration for
Ferroli Connect. It authenticates with the Ferroli cloud, reads room and boiler
telemetry, and exposes Home Assistant entities. Consult [README.md](README.md)
for user-facing setup, entity behaviour, supported modes, and troubleshooting;
keep it in sync when a change affects those topics.

`riassunto_da_chat.md` contains useful historical reverse-engineering notes
about the Android app and Topband protocol. Treat it as background, not as the
current specification: it predates MQTT support and verified controls. When
notes conflict, the current implementation and its tests are authoritative,
followed by the README. Do not copy unverified assumptions or old TODOs forward.

- Keep all root README language versions synchronized. Whenever any README is
  changed, replicate the corresponding content change in every other README
  (`README.md` and `README.*.md`) in the same update, translating prose while
  preserving technical names and configuration keys.

## Changelogs and release notes

- Organize changelogs hierarchically under the top-level categories `Added`,
  `Changed`, `Fixed`, and `Removed`. Omit any category that has no entries.
- Add topic-specific subheadings within a category when there is enough related
  content to benefit from grouping.

## Readbacks and user-facing documentation

- Treat readback mechanics and the distinction between publishing a schedule
  and the device applying it as implementation details. Explain them only in
  `docs/TECHNICAL.md`; do not include them in user guides, translations,
  service descriptions, interface copy, release notes, or other user-facing
  files.
- Internally, boiler and thermostat control state is reconciled with the
  corresponding REST or MQTT telemetry. Schedule and T1/T2/T3 device values
  are read from REST points; individual schedule days can also be requested
  over MQTT. Only valid days actually returned by the device count as
  readback. A successful publish means the packet was sent, not that the
  device applied or saved it. Keep device readback separate from any
  session-local sent shadow, which is updated only after publication and is
  lost on reload.
- Keep user-facing text focused on the available actions and ordinary status
  feedback. Do not ask users to inspect polling, queries, readback state, or
  transport delivery, and do not claim a value was applied or saved without
  the corresponding device readback.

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

## Weekly-program protocol research

The following format and caller flow have been reported from analysis of the
decompiled Ferroli Connect 1.5.3 / Topband SDK. Treat them as evidence of the
SDK serialization, not as proof of compatibility with every device firmware.
Schedule and T1/T2/T3 values are also read through REST point polling, but a
successful publish only reports that a packet was sent; do not claim that the
write itself saved or verified the value. The query details below are based on
the reported SDK request flow; hardware compatibility should still be checked
when possible.

- A week has seven daily programs, Sunday first, each with 48 half-hour slots.
  Slot values are `0` (T1/Frost), `1` (T2/Economy), or `2` (T3/Comfort).
  Temperatures for T1/T2/T3 are separate values, not encoded in the daily
  schedule.
- The SDK's `FrostTemp`, `EconTemp`, and `ComfortTemp` messages use a
  big-endian unsigned 16-bit value in tenths of a degree Celsius; the
  inspected write path converts with integer truncation of `temperature * 10`.
  The inspected `MsgBean` applies Comfort/Economy values only above 4, while
  Frost has no such threshold. Preserve this distinction if implementing the
  SDK parsing, and validate ranges against supported hardware before exposing
  controls.
- The SDK `FrostTemp`, `EconTemp`, and `ComfortTemp` classes use flags
  `0x1006`, `0x1005`, and `0x1004`, respectively. The app's setpoint dialog
  sends Comfort, Economy, and Frost messages together, after `ThermostatID2`.
- Each `Program` data payload is 26 bytes: 24 packed schedule bytes, internal
  length byte `24` (`0x18`), and type byte. `Program` initializes type to `0`;
  the inspected save caller does not set it.
- The 48 slots are packed two per byte. Byte order is reversed:
  `data[23]` contains slots 0 and 1, through `data[0]` containing slots 46 and
  47. The even slot is the high nibble; the odd slot is the low nibble. Accept
  only slot values 0, 1, and 2; reject invalid values rather than truncating
  them into nibbles.
- Day message flags are Sunday `0x101D`, Monday `0x101E`, Tuesday `0x101F`,
  Wednesday `0x1020`, Thursday `0x1021`, Friday `0x1022`, and Saturday
  `0x1023`.
- An SDK `Message` wraps the Program payload with a big-endian 16-bit flag and
  a big-endian 16-bit payload length (26); the resulting message is 30 bytes.
  `MessagePacket` has a 22-byte header followed by concatenated messages.
  Control packet type is `2`, query type is `1`, info length is `19`, and
  version code is `1`. The inspected packet builder uses a zero Wi-Fi timestamp,
  incrementing message ID, current millisecond app timestamp, and timezone
  value based on raw local offset in hours plus 12 (not DST-adjusted).
- The SDK `MessagePacket.toBytes()` analysis found no checksum or CRC. Do not
  add one without new protocol evidence.
- The save caller builds with `.thermostat(therid)`, adds one or more
  day-specific Program messages, calls `.control()`, and sends the resulting
  binary packet using the cloud-configured `TO_DEV` topic at QoS 1. The
  `.thermostat(therid)` call appends a separate `ThermostatID2` message to the
  packet; `MessagePacket.toBytes()` preserves insertion order, so this message
  precedes the Program message(s). `ThermostatID2` uses flag `0x0017`, a
  four-byte payload, and standard `Message.toBytes()` framing: big-endian flag,
  big-endian payload length `4`, then the four ID bytes. `onGetData()` obtains
  those bytes with `FormatUtil.getHexData(id)`. The exact string syntax that
  helper accepts has not been established; use the integration's strict
  thermostat-ID validation and do not accept speculative formats. The topic
  placeholders use gateway `product_code`, `device_code`, and MQTT client ID;
  do not hardcode a topic or substitute boiler/child identifiers.
- T1/T2/T3 readback comes from REST thermostat points Frost `0x1006`, Economy
  `0x1005`, and Comfort `0x1004`. These match the flags of the SDK's
  `FrostTemp`, `EconTemp`, and `ComfortTemp` message classes; keep the read and
  write mappings separately named and sourced.
  Keep device readings separate from the session-local sent shadow. Prefer a
  successfully published local value for its band, label it `sent`/unconfirmed,
  and never describe the write as saved or verified; the local shadow is lost
  on reload. Preserve the SDK's Comfort/Economy greater-than-4 parsing
  threshold, Frost's lack of that threshold, and the integration's supported
  control range.
- REST thermostat-point responses also carry daily Program payloads under
  flags `0x101D`–`0x1023` (Sunday–Saturday). The shared REST parser decodes
  only valid returned days, and runtime polling feeds them into the scheduled
  temperature sensor; do not require an MQTT query to populate available days
  or synthesize missing days as empty schedules.
- The custom schedule UI reads the thermostat on selection and can explicitly
  refresh. It may show readback only for days actually returned. When no
  readback or sent schedule exists, a local draft starts with all 336 slots set
  to T2/Economy and remains unsent until an explicit action.
- A day Query uses packet type `1` and contains `ThermostatID2`, a day-specific
  Program placeholder, `DaylightTime` (`0x0005`, payload `0x01`), and
  `InDaylightTime` (`0x0006`, payload `0x00`), in that order. The complete
  one-day request is 70 bytes. Do not treat query framing as the save format.
- A Query response contains day-specific Program messages using the day flags
  above; the shared parser validates the 22-byte packet header and each message
  length before decoding the requested day's 26-byte payload. Only received
  days enter the device-readback state; absent responses are per-day errors,
  never empty schedules. To verify a schedule write, compare a fresh device
  readback from REST polling or a new Query for each modified day against all
  48 submitted slots; MQTT QoS 1 delivery alone is not application-level
  confirmation.
- A 52-byte packet is only the 22-byte header plus one 30-byte Program message;
  it excludes the separate eight-byte `ThermostatID2` message and is not the
  complete packet emitted by the app's save flow. The full structure is the
  22-byte header, the eight-byte `ThermostatID2` message, then Program
  message(s): one day is 60 bytes total; N days are `22 + 8 + (30 * N)` bytes.

`BarViewBeSmart196` is a UI representation, not the wire payload; its
`getData()` result must not be used as the Program encoding. The separate
`BarView48` is not the T1/T2/T3 protocol representation.

Use focused codec vectors for the reported formats, and keep protocol encoding
separate from MQTT transport.

- Current code and tests define boiler point `2014` values `00` and `0A` as
  inactive and `0C` as active for the DHW activity sensor; unknown values are
  ignored. Separate decompiled-SDK getters reportedly derive heating-mode and
  DHW-mode booleans from `2014`, but the underlying bit mapping has not been
  inspected or verified. Do not infer bit masks, alter the tested DHW mapping,
  or add mode booleans from getter names alone.

## Behaviour and safety invariants

- All controls are opt-in and disabled by default. Keep thermostat control and
  boiler setpoint control separately gated by their existing config/options
  flags.
- Thermostat and boiler controls that claim a verified write require their
  existing REST/MQTT readback. Schedule and T1/T2/T3 values are also read by
  REST polling, but a successful publish only reports `sent`; update a
  session-local shadow only after publication completes and never describe
  the write itself as saved or verified.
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
node --test tests/test_ferroli_weekly_schedule_ui.cjs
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

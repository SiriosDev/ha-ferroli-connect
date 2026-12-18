<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</p>

<p align="center">Connect Home Assistant to your Ferroli Connect cloud account for live telemetry, carefully gated thermostat and boiler setpoint controls, and opt-in program sending.</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?label=release" alt="GitHub release">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License">
  <a href="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hacs.yml"><img src="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hacs.yml/badge.svg" alt="HACS validation"></a>
  <a href="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hassfest.yml"><img src="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hassfest.yml/badge.svg" alt="Hassfest validation"></a>
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.10-blue" alt="Tested with Home Assistant 2026.10">
</p>

This is an unofficial community integration; it is not an official Ferroli product. The protocol was reverse-engineered from the Ferroli Connect Android app, and only a limited set of operations has been exercised on real hardware. Use the integration cautiously and confirm behaviour on your installation.

## Why Ferroli Connect

- ☁️ Connects directly to the Ferroli Connect cloud account—no DNS workarounds or local broker setup to manage.
- 🧭 Guided configuration flow with account login and a device picker.
- 🌡️ Room thermostat and boiler water target controls are separately opt-in and confirmed by readback telemetry.
- 📡 Live MQTT boiler telemetry plus thermostat temperatures and target values polled over HTTPS.
- 🌍 Home Assistant UI strings are available in English, Spanish, Italian, Greek, Polish, and Romanian.
- 👐 MIT-licensed, unofficial community project.

## Features and entities

The integration provides `climate`, `binary_sensor`, and `sensor` platforms. The `number` platform is added when boiler setpoint control or program sending is explicitly enabled. The program option exposes three per-thermostat temperature numbers and opt-in Home Assistant services for reading and sending programs. Entity names below are their Home Assistant names; entity IDs depend on your naming settings.

Devices are organized under the gateway: the boiler, domestic-hot-water device, and a virtual heating device are its children. Each thermostat secondary device is a child of virtual heating and has its own thermostat and room-temperature sensor. Shared heating-circuit telemetry and the heating-active status remain on virtual heating.

| Entity | Platform | Behaviour |
| --- | --- | --- |
| Room thermostat | Climate | Reports room temperature, target and thermostat state. Heat/Off and heat/vacation/programming presets are gated by the control-safety option and require telemetry readback. Wire mode `0` selects programming, mode `2` selects vacation, and mode `3` is intentionally ignored. Unknown modes do not block Heat/Off commands; Heat requires a saved manual target. Schedule bands are read and written through the opt-in services below; writes report only that they were sent. |
| Heating active | Binary sensor | Read-only heating-active status from MQTT telemetry. |
| Domestic hot water active | Binary sensor | ACS state from boiler point `2014`: `00` and `0A` inactive, `0C` active; other values retain the last recognized state. |
| Boiler error | Binary sensor / diagnostic sensor / repair | Error presence comes from raw `deviceError` (`200E`) being nonzero. The diagnostic sensor shows `0` when there is no error; otherwise, the displayed `A`/`F` prefix is selected from bit 1 of raw `ErrorInfo` (`200D`). Optional model-specific catalogues provide localized fault details where available. Active errors also create a Home Assistant repair with catalogue details when available; unknown codes and devices set to “None / Third Party” receive a generic description. The repair can select a catalogue model or let you confirm that the boiler fault was addressed. |
| Gateway online / active | Binary sensor | Boolean gateway metadata exposed as binary sensors. |
| Secondary online | Binary sensor | Boolean status for each thermostat secondary device. |
| Winter/Summer mode | Sensor | Created only after MQTT telemetry or REST boiler points return a valid Summer, Winter, or Off mode (`2018`). |
| Heating modulation | Sensor | Read-only boiler heating modulation percentage from MQTT telemetry (`0–100%`). |
| Water pressure | Sensor | Read-only boiler pressure in bar; disabled by default and optionally enabled by the user. |
| Heating water temperature | Sensor | Read-only current heating-water temperature from MQTT telemetry. |
| Heating water target | Sensor / Number (opt-in) | Target telemetry; a gated Number control writes integer °C and requires matching MQTT telemetry readback. |
| Domestic hot water temperature | Sensor | Read-only current DHW temperature from MQTT telemetry. |
| Domestic hot water target | Sensor / Number (opt-in) | DHW target telemetry; a gated Number control writes integer °C and requires matching MQTT telemetry readback. |
| Room temperature | Sensor | Read-only thermostat room temperature. |
| Scheduled room temperature | Sensor | Locally calculated from a complete seven-day program and all three T1/T2/T3 temperatures. Available daily programs are polled from REST thermostat points; missing days are omitted, and the sensor remains unavailable until all seven daily programs and all three temperatures are known. The integration uses values read from thermostat points when available, otherwise values sent during this Home Assistant session. Attributes identify each value's source and mark sent temperatures as unconfirmed. |
| T1/Frost, T2/Economy, T3/Comfort temperature | Number (opt-in) | Per-thermostat program temperatures, adjustable from 5.0–35.0 °C in 0.1 °C steps. Initial values are read from thermostat points when available; successful MQTT writes update a session-local value marked sent/unconfirmed. The integration does not claim the thermostat saved the write. |
| Room target | Sensor | Read-only effective room target; may be empty if no target applies. |
| Room base target | Sensor | Read-only thermostat base target point. |
| Room saved override target | Sensor | Read-only saved override target; it is not necessarily the active target. |
| Device metadata | Device details / diagnostic sensors | Gateway device code, product code, and MAC address appear in device details when available. Boiler manufacturer, model, and serial number also appear as device details. Thermostat child code and software version appear as serial number and software version; its name labels the device. Child `sdid` and slug are diagnostic sensors, disabled by default and optionally enabled by the user. Gateway Wi-Fi signal, MCU/Wi-Fi hardware and software versions, MCU protocol, extra information, boiler owner/slug, boiler installation date, and registration time diagnostic sensors are disabled by default and can be enabled by the user. Other diagnostic sensors expose Wi-Fi module and identifier metadata. Boolean statuses are binary sensors. |

Error-code catalogues are available for BLUEHELIX HITECH RRT C, BLUEHELIX ALPHA C, BLUEHELIX HITECH RRT K 50, and BLUEHELIX THETA 24 C. Language coverage, supported codes, and additional information can vary by model.

Error-code descriptions and repair suggestions are informational only. Always
rely on the official manual for the exact boiler model and consult a qualified
technician where appropriate. Selecting a model only changes which catalogue is
used; confirming a repair dismisses the Home Assistant issue and does not send
a command to the boiler or verify that the fault has cleared.

Each thermostat's values are polled independently over HTTPS. Boiler telemetry is received over MQTT using TLS. The integration does not expose battery entities in the current implementation.

## Requirements

- Home Assistant with support for config flows and custom integrations. The integration has been run against Home Assistant Core 2026.10.x; it does not declare a minimum version.
- A Ferroli Connect cloud account with at least one device registered in the app.
- Network access from Home Assistant to the Ferroli cloud (HTTPS and MQTT over TLS).

## Installation

### Option 1: HACS

1. Open **HACS** in Home Assistant.
2. Search for **Ferroli Connect**.
3. Select **Download** and restart Home Assistant.

The repository is included in the HACS default list.

### Option 2: Custom repository (fallback)

Use this fallback if the default listing is not available.

1. In Home Assistant, open **HACS**.
2. Open the menu (⋮) and select **Custom repositories**.
3. Add the repository URL `https://github.com/netcraker01/ha-ferroli-connect` and choose category **Integration**.
4. Find **Ferroli Connect** in HACS, select **Download**, and restart Home Assistant.

## Configuration

1. Go to **Settings → Devices & services → Add integration** and search for **Ferroli Connect**.
2. Enter your Ferroli Connect username and password.
3. Select the device from the list.

The password is used for login and re-authentication and is not stored. Home Assistant's config entry stores the username, access token, user slug, and selected device metadata. Protect Home Assistant configuration files and backups because they contain the access token.

### Re-authentication

If the cloud session expires or rejects the token, Home Assistant prompts you to re-authenticate. Enter the username and password again; the integration stores the renewed token and reloads.

### Control safety option

Controls are disabled by default. You can enable thermostat temperature/Heat-Off, boiler water setpoints, and program sending independently during initial device setup or later in **Configure**. Configure preselects the effective saved state of each control. Enabling boiler setpoints exposes heating-water and DHW Number entities; enabling program sending exposes T1/T2/T3 Number entities. Existing thermostat and boiler controls require readback confirmation; program and T1/T2/T3 writes are send-only. The Number platform is removed only when both boiler setpoints and program sending are disabled. The integration reloads after options change.

### Program sending

Enable **I understand, enable program and T1/T2/T3 sends** during setup or in
**Configure**. This exposes T1/T2/T3 temperature numbers for each thermostat
and response-capable services:

- `ferroli_connect.send_weekly_program` accepts a thermostat `device_id` and a
  `program` object with `sunday` through `saturday`, each containing exactly
  48 integer slots. Slot `0` selects T1/Frost, `1` T2/Economy, and `2`
  T3/Comfort.
- `ferroli_connect.set_program_slot` accepts a thermostat `device_id`, a day,
  a start time selected from 00:00–23:30, an optional inclusive end time, and
  a slot value. Leaving the end time empty changes only the start time;
  otherwise, every half-hour slot from start through end is set to that value.
  It updates and sends that day's 48 slots using a valid day program already
  known by this instance. If no baseline is available, the integration queries
  that day before sending; it does not invent missing slots. Existing calls
  using the numeric `slot` field remain supported.
- `ferroli_connect.read_weekly_program` reads a single named `day` or, when
  omitted, queries all seven days sequentially. `timeout` sets the per-day
  response timeout in seconds (1–120, default 10). The response contains only
  days actually received, plus an `errors` mapping for days that timed out or
  failed; a missing response is never treated as an empty program.

The write services return `status: sent` after MQTT publication completes. This
does **not** mean the thermostat saved or applied the schedule: QoS 1 is not an
application-level acknowledgement. The read service returns `status: read` or
`partial`; the latter includes each day that did not return a valid response.
Read schedules are exposed on the scheduled-room-temperature sensor with
`schedule_source: device_readback`. Single-slot writes use a complete locally
sent day or valid device readback. If based on device readback, the updated day
is retained only in a session-local shadow after successful publication.
Thermostat points are polled every 60 seconds; each valid REST day is retained
in an in-memory cache, and partial responses update only the days they contain.
If the requested day is not cached, the service queries that day before
sending. Reading all seven days does not populate the complete-program send
cache. The sensor's
forecast is calculated only from a complete locally sent schedule and all
three T1/T2/T3 temperatures; device readback alone does not produce a forecast.
Temperature numbers report only their last published values and are not
confirmed by the thermostat. Session-local caches are lost when the integration
reloads.

### Program editor

When program sending is enabled, the integration registers a sidebar
panel named **Connect** followed by the localized program label, using
Home Assistant's configured language, and loads the custom Lovelace card module.
To add the card to a dashboard, add:

```yaml
type: custom:ferroli-weekly-schedule
# Optional: replace the card's default heading
# title: "Heating program"
# Optional: select the scheduled-temperature sensor to use in this card
# entity: sensor.thermostat_program_temperature
```

The card's visual editor offers an optional title field and Home Assistant
entity selector, filtered to the integration's thermostat schedule sensors.
`title` replaces the card heading; leaving it blank uses the localized default.
`entity` selects the sensor to use and hides the in-card thermostat selector;
if it is unavailable, the card falls back to an available thermostat. Existing
`device_id` card configurations remain supported as a fallback. The sidebar
panel and an unconfigured card both use Home Assistant entity and day
selectors; the entity selector is limited to compatible schedule sensors. The
sidebar panel keeps the default heading. Without a configured entity, both
interfaces let you select a thermostat with schedule sending enabled and show
the values already available from its scheduled-temperature sensor;
opening the editor does not start a separate schedule query. The current local weekday
is selected by default. **Refresh sensor** runs the normal thermostat REST poll
immediately. The 48 half-hour bars show returned T1/T2/T3 values. The colored
T3/T2/T1 zones are labelled at the left and stay visible while scrolling the
chart; drag across a zone or click it to change a slot, or use the arrow keys
when focused. On touch screens, tap a zone to change a slot and swipe horizontally
to scroll without changing values. Days without a response are not displayed, and
sending stays disabled until all seven days are available. **Confirm program**
publishes all 336 entries. If no readback or previously sent schedule is
available, a new local draft starts with every slot on T2/Economy and is not
sent until explicitly submitted. A `sent` result is never presented as a save
confirmation. Home Assistant
services and schedule sensor attributes use `1` for T1, `2` for T2, and `3` for
T3; the integration translates these values to/from the thermostat's wire
values `0`, `1`, and `2`.
The `ferroli_connect.send_weekly_program` action editor starts with all seven
days set to T2/Economy.

## Safety & trust

- Telemetry is read-only by default; each control group requires an explicit opt-in.
- Verified writes are the room thermostat target, Heat/Off thermostat modes, heating-water setpoint, and DHW setpoint; all were confirmed with readback on real hardware. Master-relay control is not a writable feature.
- A command requires fresh, known thermostat state and a valid saved manual target. After publishing, the integration reads values back over HTTPS (up to three attempts); it updates state only if the result matches, with no optimistic update.
- Program and T1/T2/T3 writes are not listed as verified writes. Their service/entity state reports only the last published value; no device-save confirmation is claimed. Reading a program is separate and does not verify a subsequent write.
- The implementation validates the thermostat mode and target before sending. Heat/Off mode commands are limited to known manual or off states. Unknown state or an unconfirmed readback blocks/reports failure rather than claiming success.
- The manual thermostat setpoint point is selected from the detected child firmware profile. Known profiles currently cover `0x1004` and `0x1010`; unknown firmware uses the conservative `0x1010` fallback until verified.
- Boiler heating modulation is decoded from the source-observed `0x2023` one-byte percentage field; values above 100 or malformed lengths are rejected.

Room target range is 5.0–35.0 °C in 0.1 °C steps and requires known Off or manual mode and saved manual target. Boiler heating-water range is 25–85 °C; DHW is 30–65 °C, both in 1 °C steps. Each write updates state only after matching readback.

## Cloud and local-broker approaches

This comparison describes this integration and a typical local-MQTT Ferroli approach (for example, [josesblas/ferroli-connect](https://github.com/josesblas/ferroli-connect)); details can vary by project and setup.

| Topic | Ferroli Connect (this) | Local-broker approach |
| --- | --- | --- |
| Setup effort | Guided cloud login and device selection in Home Assistant. | Typically requires a reachable local MQTT broker and integration-specific broker/device configuration. |
| Cloud dependency | Requires Ferroli Connect cloud HTTPS and MQTT over TLS. | Typically communicates through a local broker; cloud dependence varies by implementation and device provisioning. |
| Privacy model | Account authentication and telemetry/control traffic use Ferroli's cloud services; Home Assistant stores an access token. | Can keep device communication local, depending on the implementation and any cloud-dependent provisioning. |
| Verified control writes | Room thermostat target, Heat/Off modes, heating-water and DHW targets; writes were confirmed by live readback. | Control capabilities and verification depend on the specific project and hardware; check its documentation. |
| Translations | English, Spanish, Italian, Greek, Polish, and Romanian UI strings. | Translation availability depends on the specific project. |

## Protocol evidence and limitations

The API and packet contract were derived by static inspection of Ferroli Connect Android app version 1.5.2 (`com.szacs.ferroliconnect`) and its decompiled source. The app was not executed, and the decompiled export is not part of this repository.

**Cloud API:** The integration uses `https://eu-api.topband-cloud.com/` for form login (`POST api/token`), current-user and device lookup, MQTT credentials/configuration, token refresh, and room thermostat points.

**MQTT:** Broker configuration and topic templates come from the cloud. The integration connects over TLS, subscribes to status/message topics at QoS 2, publishes commands at QoS 1, reconnects with exponential backoff up to 60 seconds, and refreshes the MQTT password on reconnect. Incomplete device metadata or unresolved topic templates fail setup instead of being guessed.

**Limitations:** Wire mode `0` is exposed as programming, but the 7×48 program is not read from the device. The opt-in program services and T1/T2/T3 numbers only send documented messages; they do not establish that settings were saved. The forecast sensor is a session-local calculation from values sent by this integration, not device telemetry, and its cache is lost on reload. Wire mode `2` selects vacation; mode `3` is intentionally unsupported. DHW and summer modes are not modelled as heating. Boiler relay on/off is not controllable. Behaviour through cloud outages, token expiry, and re-authentication has not been live-verified. Offline tests cover codec vectors, malformed packets, thermostat point parsing, control encoding/gating, send-only program service status, entity contracts, the program UI helpers, and the legacy device cleanup guard; tests do not contact the cloud or MQTT.

## FAQ

### Where do my credentials go, and what is stored?

The password is used to authenticate and re-authenticate but is not stored. The username, access token, user slug, and selected device metadata are stored in Home Assistant's config entry. Protect your Home Assistant files and backups.

### How do I enable boiler water setpoint controls?

Enable **I understand and enable boiler water setpoint controls** during initial setup or separately in **Configure**. Its checkbox reflects the effective saved state. Heating-water and DHW writes have been readback-tested on a real boiler; the controls remain disabled by default and require matching MQTT telemetry before success is reported.

### Which Home Assistant version has been tested?

Home Assistant Core 2026.10.x. No minimum version is declared yet.

### Will it work with my boiler?

It is intended for devices registered to supported Ferroli Connect cloud accounts/receivers and visible through the account's device list. Compatibility depends on the account, receiver, and device data returned by the cloud; not every model has been verified. The integration requires cloud access from Home Assistant.

### How do I report an issue?

Open a GitHub issue with your Home Assistant and integration versions, relevant debug logs with secrets removed, and the boiler model if known. Never share passwords, access tokens, or MQTT credentials.

## Troubleshooting

- **`invalid_auth` / “Invalid username or password”**: check the credentials in the Ferroli Connect app, then retry setup or re-authenticate.
- **`no_devices` / “No devices found”**: the account has no devices visible through the cloud API.
- **`cannot_connect` / “Unable to sign in or retrieve devices”**: sign-in or device retrieval failed; check Home Assistant network access to `eu-api.topband-cloud.com`.
- **Entities unavailable**: the MQTT connection or thermostat poll may be failing. Enable debug logs and look for `Ferroli MQTT connection failed` or `Ferroli thermostat poll failed`.
- **“Enable thermostat control during setup or in integration options”**: enable the control-safety option during initial setup or under **Configure**.
- **“Temperature changes require known OFF or manual mode”** or **“A valid saved manual target is required”**: the thermostat mode or saved manual target is not suitable/known. Set manual mode on the thermostat itself first.
- **“Thermostat command was published but readback did not confirm it”**: the command may or may not have applied. Check the thermostat values on the device before retrying.
- **“Selected device lacks product_code/device_code”** or missing MQTT topic templates: the cloud returned incomplete device/MQTT data. Setup stops rather than guessing topics.
- **Legacy “Termostato” device**: an older version may have created a separate device. After successful setup, the integration removes it only when it is unique, owned by this entry, and has no linked entities; otherwise it is left in place.

To enable debug logging, add this to `configuration.yaml` and restart Home Assistant or reload logging:

```yaml
logger:
  logs:
    custom_components.ferroli_connect: debug
```

Remove secrets from logs before sharing them.

Log levels are used consistently:

- **DEBUG**: MQTT packet and poll details useful only for diagnostics.
- **INFO**: normal lifecycle events such as successful MQTT connections.
- **WARNING**: recoverable failures, such as a temporary poll or credential refresh failure.
- **ERROR**: a requested operation failed while the integration may remain available.
- **CRITICAL**: setup or background-task failures that prevent normal operation.

## Tests

The tests run without Home Assistant or a network connection:

```bash
python3 -m compileall -q custom_components tests
python3 tests/test_ferroli_codec.py
uv tool run pytest tests/test_ferroli_connect.py
node --test tests/test_ferroli_weekly_schedule_ui.cjs
```

## License

Licensed under the [MIT License](LICENSE).

Ferroli and all other product names, logos, and trademarks mentioned in this
project are the property of their respective owners. This is an unofficial
community project and is not affiliated with, endorsed by, or sponsored by
Ferroli or any other trademark owner.

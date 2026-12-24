# Ferroli Connect for Home Assistant

<p align="center">
  <img src="custom_components/ferroli_connect/brand/logo.png" alt="Ferroli Connect" width="300">
</p>

<p align="center"><strong>Cloud telemetry and carefully gated controls for Ferroli Connect systems.</strong></p>

<p align="center">
  <a href="README.es.md">🇪🇸 Español</a> ·
  <a href="README.fr.md">🇫🇷 Français</a> ·
  <a href="https://github.com/netcraker01/ha-ferroli-connect/releases"><img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?label=release" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License">
  <a href="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hacs.yml"><img src="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hacs.yml/badge.svg" alt="HACS validation"></a>
  <a href="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hassfest.yml"><img src="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hassfest.yml/badge.svg" alt="Hassfest validation"></a>
</p>

> **Unofficial community integration.** This project is not affiliated with or endorsed by Ferroli. It uses Ferroli Connect cloud services and a protocol reverse-engineered from the Android application.

## What you get

- Guided HACS installation and account configuration.
- Room thermostat climate entity with current temperature, target, Heat/Off modes, and native Home Assistant attributes.
- Live boiler telemetry through MQTT and HTTPS fallback polling.
- Heating and DHW temperatures, targets, modulation, flame/heating status, water pressure, and raw/display boiler error information.
- Gateway Wi-Fi signal and firmware diagnostics, plus boiler model and serial fields when the cloud account provides them.
- Optional heating-water and DHW setpoint controls with fresh-state checks and readback confirmation.
- English and Spanish Home Assistant UI translations.

## Quick start

1. Install **Ferroli Connect** from HACS.
2. Restart Home Assistant.
3. Open **Settings → Devices & services → Add integration**.
4. Search for **Ferroli Connect**, sign in, and select your device.
5. Keep controls disabled until telemetry is stable. Enable them later from **Configure** only if you understand the consequences.

The repository is available in the HACS default list. As a fallback, add `https://github.com/netcraker01/ha-ferroli-connect` as a custom **Integration** repository.

## Entities

| Entity | Platform | Purpose |
| --- | --- | --- |
| Room thermostat | `climate` | Room temperature, effective target, Heat/Off control, and thermostat state |
| Heating active | `binary_sensor` | Boiler heating activity |
| Heating/DHW water temperature | `sensor` | Current boiler temperatures |
| Heating modulation | `sensor` | Boiler modulation percentage |
| Water pressure | `sensor` | Pressure reported by the boiler protocol |
| Boiler error code | `sensor` | Raw/display error information when available |
| Gateway diagnostics | `sensor` | Wi-Fi signal and gateway firmware |
| Boiler metadata | `sensor` | Model and serial number when returned by Ferroli cloud |
| Heating/DHW targets | `sensor`, optional `number` | Readback targets and gated setpoint controls |

Entity IDs depend on the names assigned by Home Assistant. The `number` entities are created only after the boiler setpoint safety option is enabled.

## Safety by design

- Telemetry is read-only by default.
- Thermostat and boiler writes require explicit options.
- Commands validate the current mode, target range, and freshness of state.
- Boiler setpoint writes update Home Assistant only after matching telemetry readback; there are no optimistic updates.
- Unknown packet layouts, incomplete cloud metadata, and failed readback are rejected instead of guessed.
- Master-relay control is intentionally not exposed.

Supported control ranges are 5–35 °C for the room target, 25–85 °C for heating water, and 30–65 °C for DHW. Boiler controls use whole-degree steps.

## Requirements and privacy

- Home Assistant with config-flow and custom-integration support. The current release was validated with Home Assistant Core 2026.12.x.
- A Ferroli Connect cloud account with at least one registered device.
- HTTPS and MQTT-over-TLS access from Home Assistant to Ferroli cloud services.

Your password is used for login and re-authentication but is not stored. Home Assistant stores the username, access token, user slug, and selected device metadata in its config entry. Protect Home Assistant configuration files and backups.

## Known limitations

- The weekly 7×48 Ferroli program and room schedule bands are not decoded.
- In automatic mode, the room target is shown only when an active saved override exists.
- Boiler relay on/off and DHW/summer mode controls are not exposed.
- Boiler model and serial sensors remain unavailable when Ferroli's cloud returns empty metadata.
- Compatibility depends on the receiver, account, and data returned by Ferroli cloud; not every boiler model has been verified.
- Tests are offline and do not contact Ferroli cloud or MQTT.

## Troubleshooting

Enable debug logs:

```yaml
logger:
  logs:
    custom_components.ferroli_connect: debug
```

| Symptom | Check |
| --- | --- |
| `invalid_auth` | Verify credentials in the Ferroli Connect app and re-authenticate |
| `no_devices` | Confirm that the account has a registered device visible in the app |
| Entities unavailable | Check HTTPS/MQTT reachability and integration debug logs |
| Boiler metadata unavailable | The cloud may return empty model/serial fields; this is not inferred from the gateway |
| Setpoint write rejected | Enable the relevant safety option and confirm fresh telemetry/readback |

Open an issue with your Home Assistant version, integration version, sanitized logs, and boiler model if known. Never include passwords, tokens, or MQTT credentials.

## Technical notes

The cloud and packet contracts were derived by static inspection of Ferroli Connect Android app 1.5.2 (`com.szacs.ferroliconnect`). The app was not executed, and the decompiled export is not included here. MQTT uses TLS, subscribes to status topics at QoS 2, publishes commands at QoS 1, and refreshes credentials after reconnect.

## Development

```bash
python3 - <<'PY'
import importlib.util
from pathlib import Path

for path in (Path("tests/test_ferroli_codec.py"), Path("tests/test_ferroli_connect.py")):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tests = [fn for name, fn in vars(module).items()
             if name.startswith("test_") and callable(fn)]
    for test in tests:
        test()
    print(f"{path}: {len(tests)} passed")
PY
```

## License

MIT. See [LICENSE](LICENSE).

# 🔥 Ferroli Connect for Home Assistant

<p align="center">
  <img src="custom_components/ferroli_connect/brand/logo.png" alt="Ferroli Connect Community Integration" width="700">
</p>

<p align="center"><strong>Bring your Ferroli Connect thermostat and boiler into one clear, safe Home Assistant dashboard.</strong></p>

<p align="center">
  <a href="README.es.md">🇪🇸 Español</a> ·
  <a href="README.fr.md">🇫🇷 Français</a> ·
  <a href="https://github.com/netcraker01/ha-ferroli-connect/releases"><img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?style=for-the-badge&label=LATEST%20RELEASE" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge" alt="MIT License">
</p>

<p align="center">
  <a href="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hacs.yml"><img src="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hacs.yml/badge.svg" alt="HACS validation"></a>
  <a href="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hassfest.yml"><img src="https://github.com/netcraker01/ha-ferroli-connect/actions/workflows/hassfest.yml/badge.svg" alt="Hassfest validation"></a>
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.12-41bdf5?logo=homeassistant&logoColor=white" alt="Home Assistant 2026.12">
</p>

> **Unofficial community integration.** Not affiliated with or endorsed by Ferroli. This project uses Ferroli Connect cloud services and a protocol reverse-engineered from the Android application.

<p align="center">
  <img src="docs/architecture.svg" alt="Ferroli Connect architecture" width="100%">
</p>

## ✨ What you can do

Connect your Ferroli account to Home Assistant and see the room, boiler, and gateway in one place:

| Area | Included |
| --- | --- |
| **Room** | Current temperature, effective target, Heat/Off mode, thermostat state, native climate attributes |
| **Boiler** | Heating/DHW temperatures and targets, modulation, flame/heating activity, pressure, error information |
| **Gateway** | Wi-Fi signal, firmware, device metadata, resilient MQTT reconnect and HTTPS fallback polling |
| **Controls** | Optional room and boiler setpoints, validated before sending and confirmed by readback |

<p align="center">
  <img src="docs/entity-map.svg" alt="Ferroli Connect entity map" width="100%">
</p>

## 🚀 Installation

### Option 1 — Home Assistant / HACS

1. Open **HACS** in Home Assistant.
2. Search for **Ferroli Connect**.
3. Select **Download** and restart Home Assistant.

### Option 2 — Custom repository

If the repository is not listed, add `https://github.com/netcraker01/ha-ferroli-connect` as a custom HACS repository with category **Integration**. Download the integration and restart Home Assistant.

### Option 3 — Manual installation

1. Download the latest [GitHub release](https://github.com/netcraker01/ha-ferroli-connect/releases).
2. Copy `custom_components/ferroli_connect` into your Home Assistant `custom_components` directory.
3. Restart Home Assistant.

## ⚙️ Setup

1. Go to **Settings → Devices & services → Add integration**.
2. Search for **Ferroli Connect**.
3. Enter your Ferroli Connect username and password.
4. Select the device to add.
5. Keep controls disabled until telemetry is stable.

Your password is used for login and re-authentication but is not stored. Home Assistant stores the username, access token, user slug, and selected device metadata. Protect your Home Assistant configuration and backups.

## 📊 Monitoring entities

| Entity | Platform | Reports |
| --- | --- | --- |
| Room thermostat | `climate` | Room temperature, target and Heat/Off state |
| Heating active | `binary_sensor` | Boiler heating activity |
| Heating/DHW temperature | `sensor` | Current boiler temperatures |
| Heating modulation | `sensor` | Boiler modulation percentage |
| Water pressure | `sensor` | Pressure reported by the boiler |
| Boiler error code | `sensor` | Raw/display code when available |
| Gateway diagnostics | `sensor` | Wi-Fi signal and gateway firmware |
| Boiler metadata | `sensor` | Model and serial when returned by Ferroli cloud |
| Heating/DHW targets | `sensor` | Current readback targets |

Entity IDs are assigned by Home Assistant. Values that Ferroli does not provide are intentionally left unavailable rather than guessed.

## 🎛️ Controls require explicit authorisation

Adding the integration enables readings only. Controls are independent opt-ins under **Configure**:

- Room thermostat temperature and Heat/Off control.
- Heating-water and DHW target controls.

Every write:

1. Checks the current mode and a fresh known target.
2. Validates the allowed range.
3. Sends the command only after validation.
4. Updates Home Assistant only after matching telemetry readback.

Supported ranges: room target **5–35 °C**, heating water **25–85 °C**, and DHW **30–65 °C**. Boiler targets use 1 °C steps. Master-relay control is intentionally not exposed.

## 🛡️ Safety, privacy, and limitations

- Telemetry is read-only by default.
- Unknown packet layouts and incomplete metadata are rejected instead of guessed.
- MQTT uses TLS; the integration refreshes credentials after reconnect.
- The weekly 7×48 programme and schedule bands are not implemented.
- Boiler relay on/off and DHW/summer mode controls are not exposed.
- Boiler model and serial remain unavailable when Ferroli's cloud returns empty fields.
- Compatibility depends on the receiver, account, and data returned by Ferroli; not every model has been verified.

## 🧰 Troubleshooting

Enable debug logs:

```yaml
logger:
  logs:
    custom_components.ferroli_connect: debug
```

| Symptom | Action |
| --- | --- |
| `invalid_auth` | Verify credentials in the Ferroli Connect app and re-authenticate |
| `no_devices` | Confirm that the account has a registered device visible in the app |
| Entities unavailable | Check HTTPS/MQTT reachability and integration logs |
| Boiler model/serial unavailable | Ferroli cloud may return those fields empty; the gateway model is not used as a substitute |
| Setpoint write rejected | Enable the relevant safety option and confirm fresh telemetry/readback |

Open an issue with your Home Assistant and integration versions plus sanitized logs. Never share passwords, tokens, or MQTT credentials.

## 🧪 Development

The project is tested offline without contacting Ferroli cloud or MQTT:

```bash
python3 -m pytest -q
```

The protocol contract was derived by static inspection of Ferroli Connect Android app 1.5.2 (`com.szacs.ferroliconnect`). The app was not executed, and the decompiled export is not included in this repository.

## 🤝 Contributing

Bug reports, compatibility feedback, documentation improvements, and safe protocol evidence are welcome. Please keep changes source-backed and explain how they were verified.

## 📄 License and disclaimer

MIT License. This is a community project. Always verify critical heating changes on the physical equipment and follow Ferroli's official documentation and a qualified technician's advice.

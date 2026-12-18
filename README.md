<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</p>

# Ferroli Connect for Home Assistant

🇬🇧English | [🇪🇦Español](README.es.md) | [🇮🇹Italiano](README.it.md) | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | [🇷🇴Română](README.ro.md)

<p align="center">Bring your Ferroli Connect boiler and thermostats into Home Assistant: check temperatures and status, manage setpoints, and optionally send weekly schedules.</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?label=release" alt="Latest release">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.10-blue" alt="Tested with Home Assistant 2026.10">
</p>

> **Unofficial community integration.** This project is not made, approved,
> endorsed, or supported by Ferroli and is not affiliated with the company.
> Ferroli and all other product names, logos, and trademarks belong to their
> respective owners. Compatibility depends on your devices and the data
> available through Ferroli Connect.

## What you can do

Connect your Ferroli Connect account to Home Assistant to see boiler and
thermostat information in one place:

- check room temperature and thermostat status;
- view heating-water and domestic-hot-water temperatures, activity, and boiler
  error status;
- adjust thermostat and boiler setpoints after enabling their controls;
- view and edit weekly programs with a dedicated panel and dashboard card.

Readings are informational, and available features depend on the data supplied
by your system and the cloud service. Boiler relay on/off control is not
available.

## Installation

You need Home Assistant and a Ferroli Connect account with at least one device
visible in the app. Home Assistant must be able to reach Ferroli Connect
services. The integration has been tested with Home Assistant Core 2026.10.x;
no minimum version is currently declared.

### 1. Install from Marketplace

1. Open **Marketplace** in Home Assistant.
2. Search for **Ferroli Connect**.
3. Open the integration listing and select **Install**.
4. Follow any prompts to finish setup or restart Home Assistant.

If it is not listed, add
`https://github.com/netcraker01/ha-ferroli-connect` under
**Marketplace → Add from link**.
Then download Ferroli Connect and, if needed, restart Home Assistant.

### 2. Install with HACS (2026.11 and previous)

If Ferroli Connect is not available in Marketplace, you can use HACS:

1. Open **HACS → Integrations → Explore & Download**.
2. Search for **Ferroli Connect**, open its page, and select **Download**.
3. Restart Home Assistant.

If it is not listed, add
`https://github.com/netcraker01/ha-ferroli-connect` under
**HACS → ⋮ → Custom repositories**, choosing the **Integration** category.
Then download Ferroli Connect and restart Home Assistant.

### 3. Manual installation

1. Download the latest release from
   [GitHub Releases](https://github.com/netcraker01/ha-ferroli-connect/releases/latest).
2. In your Home Assistant configuration directory (the directory containing
   `configuration.yaml`), create `custom_components` if it does not exist.
3. Copy the `custom_components/ferroli_connect` folder from the downloaded
   files into that directory. The final path must be
   `custom_components/ferroli_connect/manifest.json`.
4. Restart Home Assistant.

To update a manual installation, replace the integration folder with the
folder from the newer release and restart Home Assistant.

## Setup

1. Go to **Settings → Devices & services → Add integration**.
2. Search for **Ferroli Connect** and enter your account username and password.
3. Select the device to add.
4. Optionally select your boiler model for error-code information.

Your password is used to sign in and is not stored. Home Assistant stores your
username and an access token to maintain the connection. Protect your Home
Assistant configuration and backups.

If the token expires, Home Assistant will ask you to sign in again. Enter your
Ferroli Connect credentials to renew the connection.

## Features

### Monitoring

Without enabling any controls, Home Assistant can show room temperature and
thermostat status, heating-water and domestic-hot-water temperatures, heating
and burner activity, water pressure, heating modulation, and Summer/Winter
mode when the device reports it. Some readings and diagnostic entities depend
on the data supplied by your model.

### Boiler error information

Optional error-code catalogues are available for these boiler models:

- [BLUEHELIX HITECH RRT C](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.pdf)
- [BLUEHELIX ALPHA C](custom_components/ferroli_connect/error_codes/bluehelix_alpha_c.pdf)
- [BLUEHELIX HITECH RRT K 50](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_k_50.pdf)
- [BLUEHELIX THETA 24 C](custom_components/ferroli_connect/error_codes/bluehelix_theta_24_c.pdf)

Descriptions are guidance only, not a diagnosis. Always consult the official
boiler manual and a qualified technician. Confirming a repair in Home
Assistant only dismisses the notification; it does not send a command to the
boiler or verify that the fault has been fixed.

<details>
<summary>Contribute an error-code catalogue</summary>

Have a boiler model that is not listed? Help expand the catalogues by
contributing a JSON file that follows the structure of an
[existing catalogue](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.json),
including its localized `definitions`, `extras`, and `codes` sections. Open a
pull request with the catalogue and register its model in
[`const.py`](custom_components/ferroli_connect/const.py); if you need help,
open an [issue](https://github.com/netcraker01/ha-ferroli-connect/issues).
</details>

## Controls require your explicit authorization

Adding the integration only enables readings. **No control is authorized
automatically.** During device setup, explicitly tick each option you want,
or later open **Settings → Devices & services → Ferroli Connect → Configure**
and enable it there. The three permissions are independent:

- **“I understand, enable thermostat control”** — adds room thermostat
  temperature and mode controls. Home Assistant waits for an updated reading
  that matches a command.
- **“I understand, enable boiler setpoint control”** — adds heating-water and
  domestic-hot-water target controls. Home Assistant waits for matching
  telemetry.
- **“I understand, enable program and T1/T2/T3 sends”** — adds program
  temperature controls, the schedule editor, and schedule sending. Sending is
  reported as **sent**, but this does not confirm the thermostat saved or
  applied the change.

If an option is left unchecked, its controls are not created. You can change
these choices later in **Configure**; Home Assistant reloads the integration
after the options are saved.

Thermostat control supports **Heat/Off** and **Manual**, **Vacation**, and
**Programming** presets. Some changes require the thermostat to report a known
state and a saved manual target first.

Supported setpoint ranges:

- heating water: **25–85 °C**, in 1 °C steps;
- domestic hot water: **30–65 °C**, in 1 °C steps;
- room target: **5–35 °C**, in 0.5 °C steps;
- T1/T2/T3 program temperatures: **5–35 °C**, in 0.5 °C steps.

## Weekly schedule

Enable **“I understand, enable program and T1/T2/T3 sends”** in the
integration options. You can then open **Connect Program** from the sidebar or
add the schedule card to a dashboard. The card has a visual editor with an
optional title and a selector for the schedule sensor. You can also configure
it in YAML:

```yaml
type: custom:ferroli-weekly-schedule
title: Heating schedule # optional
entity: sensor.thermostat_program_temperature # optional; select in the visual editor
# device_id: "0123ABCD" # legacy fallback for existing dashboards; prefer entity
```

`type` is required. `title` changes the card heading. `entity` selects a
thermostat's scheduled-temperature sensor; when set, the card's in-card
thermostat selector is hidden. Both optional fields can be set in the visual
editor.
Existing dashboards may continue to use the legacy `device_id` field; for new
cards, select a schedule sensor with `entity` instead.

Choose a thermostat and day, refresh its readings, and edit half-hour periods.
The three bands are **T1 – Frost**, **T2 – Economy**, and **T3 – Comfort**.

The integration reads program days and T1/T2/T3 temperatures during polling.
Only days actually returned by the thermostat are shown, and all seven days
must be available before sending a complete week. If no schedule is available,
the editor starts with a T2/Economy draft; it is **not sent unless you submit
it**.

A successful send confirms publication only; it does not prove that the
thermostat saved or applied the change. Where shown, a sent value is labelled
**sent / unconfirmed**. Session-local sent indicators are lost when the
integration reloads, and polling continues to provide device readings.

## Privacy and limitations

- The integration communicates with Ferroli Connect cloud services; you do not
  need to configure a local MQTT broker.
- This integration connects to the same servers as the Ferroli Connect app.
  Like the app, its functionality depends directly on an Internet connection
  to those services. If you have the technical experience and hardware to execute
  a DNS redirection, you can use this local alternative:

  [![GitHub repository of the Local Alternative](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)
  [![Direct link of the Local Alternative in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- Your password is not stored, but the access token is. Protect Home Assistant
  files and backups.
- This is a community project; not every boiler, thermostat, or firmware
  combination has been verified.
- Weekly programs and T1/T2/T3 values are read by polling, but publishing a
  change does not itself confirm that the device saved it.
- Boiler relay control and alarm-history lookup are not available.
- Home Assistant interface translations are provided in English, Spanish,
  Italian, Greek, Polish, and Romanian.

For service details, protocol boundaries, and test instructions, see the
[technical reference](docs/TECHNICAL.md) (English).

## Troubleshooting

- **Invalid credentials:** check your Ferroli Connect username and password,
  then retry. If already set up, complete Home Assistant's reauthentication
  prompt.
- **No devices found:** make sure the account has a registered device visible
  in the Ferroli Connect app.
- **Entities unavailable:** check Home Assistant's internet connection and
  that the device is reachable through Ferroli Connect. Entity availability
  can vary with the data supplied by the device.
- **A command is rejected:** check that its control option is enabled. The
  thermostat may also need to report a known state and saved manual target.
- **Incomplete schedule:** refresh the thermostat readings. Missing days are
  not filled automatically; all seven must be available to send the week.

To report an issue, open a
[GitHub issue](https://github.com/netcraker01/ha-ferroli-connect/issues) with
your boiler model and Home Assistant and integration versions. Remove
passwords, tokens, and credentials from logs before sharing them.

## License and trademarks

Released under the [MIT License](LICENSE). Ferroli and all other mentioned
product names, logos, and trademarks belong to their respective owners.

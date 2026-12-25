<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</div>
<br>
<div align="center">

[![Latest Release](https://img.shields.io/github/v/release/SiriosDev/ha-ferroli-connect?label=release&style=for-the-badge)][RELEASE_URL]
[![License](https://img.shields.io/github/license/SiriosDev/ha-ferroli-connect?style=for-the-badge)][LICENSE_URL]
[![Working on Home Assistant 2026.12](https://img.shields.io/badge/Home%20Assistant-2026.12-blue?style=for-the-badge)][HA_URL]

[![Release Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/release-source.yml?style=for-the-badge&label=Release)][RELEASE_WF_URL]
[![HACS Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hacs.yml?style=for-the-badge&label=HACS)][HACS_WF_URL]
[![Hassfest Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hassfest.yml?style=for-the-badge&label=Hassfest)][HASSFEST_WF_URL]
[![Error Catalogue Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/validate-error-catalogues.yml?style=for-the-badge&label=Catalogues)][ERROR_WF_URL]

</div>

[HA_URL]: https://home-assistant.io/
[LICENSE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/blob/main/LICENSE
[RELEASE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release.yml
[RELEASE_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release-source.yml
[HACS_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hacs.yml
[HASSFEST_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hassfest.yml
[ERROR_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/validate-error-catalogues.yml

# Ferroli Connect for Home Assistant

🇬🇧English | [🇪🇦Español](README.es.md) | [🇮🇹Italiano](README.it.md) | [🇫🇷Français](README.fr.md) | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | [🇷🇴Română](README.ro.md)

> Special thanks to [@netcraker01](https://github.com/netcraker01) for creating the original integration and laying the foundation for this project.

**Bring your Ferroli Connect boiler and thermostats into Home Assistant: check temperatures and status, manage setpoints, and optionally send weekly schedules.**

## What you can do

Connect your Ferroli Connect account to Home Assistant to see boiler and
thermostat information in one place:

- Monitor and Edit Room and Water Temperatures or Thermostat Status
  - Including burner activity and modulation or Error Codes with descriptions;
- View and edit weekly schedules through a dedicated panel or dashboard card.

> [!TIP]
>
> The readings are for reference only; always rely on the actual hardware and
> the manufacturer's instructions.
> Available features may vary depending on the data provided by the boiler.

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
`https://github.com/SiriosDev/ha-ferroli-connect` under
**Marketplace → Add from link**.
Then download Ferroli Connect and, if needed, restart Home Assistant.

### 2. Install with HACS (2026.11 and previous)

If Ferroli Connect is not available in Marketplace, you can use HACS:

1. Open **HACS → Integrations → Explore & Download**.
2. Search for **Ferroli Connect**, open its page, and select **Download**.
3. Restart Home Assistant.

If it is not listed, add
`https://github.com/SiriosDev/ha-ferroli-connect` under
**HACS → ⋮ → Custom repositories**, choosing the **Integration** category.
Then download Ferroli Connect and restart Home Assistant.

### 3. Manual installation

1. Download the latest release from
   [GitHub Releases](https://github.com/SiriosDev/ha-ferroli-connect/releases/latest).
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

The integration creates monitoring entities from the data reported by your
gateway, boiler, and thermostats. Some readings are model-dependent or appear
only when the device reports a valid value.

| Entity                         | What it reports                                                                                                                                                                   | Depends on Device |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------- |
| Room Thermostat                | Current room temperature, target temperature, states: `Off` (through **Climtate Entity** `State`) and `Manual`, `Vacation`, or `Schedule` (through **Climtate Entity** `Preset`). | ❌                |
| Room Temperature               | Current temperature reported by each thermostat.                                                                                                                                  | ❌                |
| Heating Water Temperature      | Current Heating Water temperature.                                                                                                                                                | ❌                |
| Domestic Hot Water Temperature | Current Domestic Hot Water temperature.                                                                                                                                           | ❌                |
| Burner Activity                | Whether the burner is lit.                                                                                                                                                        | ❌                |
| Burner Modulation              | Burner modulation in percent.                                                                                                                                                     | ✔️                |
| Heating Water Activity         | Whether Heating Water activity is active.                                                                                                                                         | ✔️                |
| Domestic Hot Water Activity    | Whether DHW activity is active.                                                                                                                                                   | ✔️                |
| Water Pressure                 | Pressure in bar, when reported. (Disabled by default.)                                                                                                                            | ✔️                |
| Boiler error                   | An error indicator with an error code indicator and, when available, a short description of the anomaly, the cause, and the possible solution. [⚠️](#boiler-error-information)    | ✔️                |
| Winter/Summer mode             | Summer, Winter, or Off (Exist only if the device supports it)                                                                                                                     | ✔️                |
| Device diagnostics             | Gateway, boiler, and thermostat identifiers, versions, signal, and other metadata when supplied. (Disabled by default.)                                                           | ✔️                |

### Controls

> [!WARNING]
>
> Controls are created only when their corresponding authorization is enabled in
> setup or integration options. See [Controls require your explicit authorization](#controls-require-your-explicit-authorization)
> for the permissions and supported ranges.

| Control                               | What it allows                                                                                                                                      |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Room Thermostat                       | Set the room target temperature and the mode through Off (**Climate Entity** `Mode`), Manual, Vacation, and Schedule (**Climate Entity** `Preset`). |
| Heating Water Target                  | Set the boiler Heating Water target from 25–85 °C in 1 °C steps.                                                                                    |
| Domestic Hot Water Target             | Set the boiler DHW target from 30–65 °C in 1 °C steps.                                                                                              |
| Weekly Schedule                       | Edit and send thermostat schedules with the panel, dashboard card, or actions below.                                                                |
| Schedule Temperatures/Heating _Zones_ | Set Frost, Economy, and Comfort temperatures from 5–35 °C in 0.5 °C steps.                                                                          |

Internal Boiler Relay is unavailable for direct control through Connect™. This control is not provided.

Depending on how the gateway handles a control command, it may be delivered
without being applied. For critical changes, such as schedules or water
temperatures, verify the result after the next polling update or reload the
integration. For schedule changes, you can also use the refresh button in the
schedule card or panel to request updated data.

#### Weekly Schedule

| Schedule detail       | Behavior                                                                                                       |
| --------------------- | -------------------------------------------------------------------------------------------------------------- |
| Week and time slots   | Seven days, Sunday first, with 48 half-hour periods per day.                                                   |
| Schedule Temperatures | `1` = T1/Frost, `2` = T2/Economy, and `3` = T3/Comfort. The three band temperatures are configured separately. |
| Sending               | A full-week send requires all seven days.                                                                      |

##### Card and Panel

After enabling schedule sending, open **Connect Schedule** in the Home Assistant
sidebar or add the custom card to a dashboard. The card can follow a specific thermostat.

```yaml
type: custom:ferroli-weekly-schedule
title: Heating schedule # optional
entity: sensor.thermostat_program_temperature # optional; select in the visual editor
show_temperatures: false # optional; defaults to true
show_title: false # optional; defaults to true
# device_id: "0123ABCD" # legacy fallback for existing dashboards; prefer entity
```

| YAML option                        | Required | Description                                                                                                                                              |
| ---------------------------------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`                             | Yes      | Must be `custom:ferroli-weekly-schedule`.                                                                                                                |
| `title`                            | No       | Changes the card heading.                                                                                                                                |
| `show_title`                       | No       | Shows the card heading. Defaults to `true`; this option does not affect the panel title bar.                                                             |
| `entity`                           | No       | Selects a thermostat's scheduled-temperature sensor. When set, the in-card thermostat selector is hidden. You can also choose this in the visual editor. |
| `device_id`                        | No       | Legacy fallback for existing dashboards. Prefer `entity` for new cards.                                                                                  |
| `show_temperatures`                | No       | Shows the T1/T2/T3 temperature controls next to the day selector. Defaults to `true`.                                                                    |
| `show_active_slot`                 | No       | Highlights the current half-hour period. Defaults to `true`; disable it in the visual editor or set it to `false`.                                       |
| `t1_color`, `t2_color`, `t3_color` | No       | Override the T1, T2, and T3 colors. Set each as an RGB list (for example, `[52, 152, 219]`); omitted colors use the Home Assistant theme.                |
| `active_slot_color`                | No       | Sets the active-period highlight color as an RGB list (for example, `[46, 125, 50]`). If omitted, the Home Assistant theme color is used.                |

| Card/Panel Feature   | Behavior                                                                                                                                                                       |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Thermostat Selector  | Choose a Thermostat (by it's Schedule Entity) through the card's interface; (Auto Hide when a single thermostat is selected in the card configuration)                         |
| Day Selector         | Choose a Day of the week, Sunday - Saturday, by default it shows the current day.                                                                                              |
| Temperature Controls | Set T1/Frost, T2/Economy, and T3/Comfort temperatures next to the day selector. The card can hide these controls with `show_temperatures: false`; the panel always shows them. |
| Visual editor        | Configure the active-time highlight and the T1/T2/T3 and highlight colors in the card's visual editor.                                                                         |
| Panel header         | Shows the panel title and a back button; the refresh action stays on the right.                                                                                                |
| Refresh              | Refresh the Schedule data.                                                                                                                                                     |
| Edit schedule        | Change half-hour periods using **T1 – Frost**, **T2 – Economy**, or **T3 – Comfort**. Slide and click on the zones to modify them.                                             |
| Edit Temperature     | Change the temperature for **T1 – Frost**, **T2 – Economy**, or **T3 – Comfort**.                                                                                              |

##### Actions

These response-enabled services are available when schedule sending is enabled.
Select the thermostat device in Home Assistant; schedule values use `1` for T1,
`2` for T2, and `3` for T3.

| Service                             | Fields and behavior                                                                                                            |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `ferroli_connect.set_schedule`      | Requires all seven day lists, each with exactly 48 values (`1`, `2`, or `3`). Sends the complete schedule;                     |
| `ferroli_connect.set_schedule_slot` | Requires a day, start slot index (`0`–`47`), and value (`1`–`3`). An optional inclusive end slot index changes the full range. |
| `ferroli_connect.read_schedule`     | Reads one selected day or the full week. The optional timeout is 1–120 seconds (default 10).                                   |

##### `ferroli_connect.set_schedule`

| Field               | Required | Description                                                                                                                                                                             |
| ------------------- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Target device       | Yes      | Select the thermostat device in Home Assistant.                                                                                                                                         |
| `sunday`–`saturday` | Yes      | Supply all seven day lists. Each list must contain exactly 48 half-hour values: `1` for T1/Frost, `2` for T2/Economy, or `3` for T3/Comfort. The lists follow Sunday-to-Saturday order. |

Example:

```yaml
service: ferroli_connect.set_schedule
target:
  device_id: "0123ABCD"
data:
  sunday:
    - 1 # 00:00–00:30
    - 2 # 00:30–01:00
    - 3 # 01:00–01:30
    # ... 45 more values ...
  monday: # Same as sunday
  tuesday: # Same as sunday
  wednesday: # Same as sunday
  thursday: # Same as sunday
  friday: # Same as sunday
  saturday: # Same as sunday
```

##### `ferroli_connect.set_schedule_slot`

| Field         | Required | Description                                                                                     |
| ------------- | -------- | ----------------------------------------------------------------------------------------------- |
| Target device | Yes      | Select the thermostat device in Home Assistant.                                                 |
| `day`         | Yes      | Day to change: `sunday`, `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, or `saturday`. |
| `start_time`  | Yes      | Half-hour slot index from `0` to `47`; for example, `13` is 06:30.                              |
| `end_time`    | No       | Optional inclusive end slot index from `0` to `47`.                                             |
| `value`       | Yes      | Temperature band: `1` for T1/Frost, `2` for T2/Economy, or `3` for T3/Comfort.                  |

Example:

```yaml
service: ferroli_connect.set_schedule_slot
target:
  device_id: "0123ABCD"
data:
  day: monday
  start_time: 13
  end_time: 16 # optional, inclusive; omit to change only slot 13
  value: 2
```

The service uses a valid known schedule for that day. If no baseline is available,
it reads the day before changing the requested slot.

### Boiler error information

Error-code catalogues are optional.
In the config flow, the selector shows available boilers as
`<manufacturer> - <boiler name>`.

<details>
<summary>Ferroli</summary>

- [Bluehelix Hitech Rrt C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json)
- ⚠️⚠️ **Not tested on real boilers, but should work** ⚠️⚠️
- [Atlas D](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d.json)
- [Atlas D Eco 30 42 K 100 130 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_30_42_k_100_130_unit.json)
- [Atlas D Eco 56 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_56_unit.json)
- [Atlas D Eco Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_si_unit.json)
- [Atlas D Eco Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_unit.json)
- [Bluehelix Alpha C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_alpha_c.json)
- [Bluehelix Hitech B 34 K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_b_34_k_50.json)
- [Bluehelix Hitech Rrt H 2022](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2022.json)
- [Bluehelix Hitech Rrt H 2025](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2025.json)
- [Bluehelix Hitech Rrt K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_k_50.json)
- [Bluehelix Theta 24 C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_theta_24_c.json)
- [Divatech D Ln C](custom_components/ferroli_connect/error_codes/Ferroli/divatech_d_ln_c.json)
- [Silent D Eco 30 Cond K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_k_100_unit.json)
- [Silent D Eco 30 Cond Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_si_unit.json)
- [Silent D Eco 30 Cond Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_unit.json)
- [Silent D Eco 30 K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_k_100_unit.json)
- [Silent D Eco 30 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_si_unit.json)
- [Silent D Eco 30 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_unit.json)
- [Silent D Eco 40 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_40_si_unit.json)
- ⚠️⚠️ **Not tested on real boilers, peut ne pas fonctionner correctement** ⚠️⚠️
- [Force W](custom_components/ferroli_connect/error_codes/Ferroli/force_w.json)
- [Mach](custom_components/ferroli_connect/error_codes/Ferroli/mach.json)
- [Opera](custom_components/ferroli_connect/error_codes/Ferroli/opera.json)

</details>

> [!WARNING]
>
> Descriptions are guidance only, not a diagnosis. Always consult the official manual
> for the boiler and gateway and/or a qualified technician. Confirming a repair in Home
> Assistant only dismisses the notification; it does not send a command to the
> boiler or verify that the fault has been fixed.

<details>
<summary>Contribute an error-code catalogue</summary>

See the [contribution guide](CONTRIBUTING.md) for the catalogue structure,
source and validation requirements.

Have a boiler model that is not listed? Help expand the catalogues by
contributing a JSON file that follows the structure of an
[existing catalogue](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json),
including its root-level `name` and localized `definitions`, `extras`, and
`codes` sections. Place it in a manufacturer subfolder; the selector discovers
catalogues automatically. Open a pull request with the catalogue; if you need
help, open an [issue](https://github.com/SiriosDev/ha-ferroli-connect/issues).

</details>

## Controls require your explicit authorization

Due the nature of these controls, and the potential impact they can have on your system,
explicit authorization is required before any control can be used.
Adding the integration only enables readings. **No control is authorized automatically**
During device setup, explicitly tick each option you want,
or later open **Settings → Devices & services → Ferroli Connect → Configure**
and enable it there. The three permissions are independent:

- **“I understand, enable thermostat control”** — adds room thermostat
  temperature and mode controls.
- **“I understand, enable boiler setpoint control”** — adds Heating Water and
  Domestic Hot Water target controls.
- **“I understand, enable schedule and T1/T2/T3 temperature sends”** — adds schedule
  temperature controls, the schedule editor, and schedule sending.

If an option is left unchecked, its controls are not created. You can change
these choices later in **Configure**.

Thermostat control supports **Heat/Off** and **Manual**, **Vacation**, and
**Schedule** presets.

Supported setpoint ranges:

- heating water: **25–85 °C**, in 1 °C steps;
- domestic hot water: **30–65 °C**, in 1 °C steps;
- room target: **5–35 °C**, in 0.5 °C steps;
- T1/T2/T3 schedule temperatures: **5–35 °C**, in 0.5 °C steps.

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
- Boiler relay control and alarm-history lookup are not available.
- Home Assistant interface translations are provided in English, Spanish,
  Italian, French, Greek, Polish, and Romanian.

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
- **A command is rejected:** check that its control option is enabled.

To report an issue, open a
[GitHub issue](https://github.com/SiriosDev/ha-ferroli-connect/issues) with
your boiler model and Home Assistant and integration versions. Remove
passwords, tokens, and credentials from logs before sharing them. Choose the
matching issue form, and read the [contribution guide](CONTRIBUTING.md) before
opening a pull request.

## AI Usage

The reverse-engineering phase for this integration was carried out entirely
with AI assistance and without dedicated human supervision. AI was also used
to research sources and documentation, draft commit messages, and assit code writing
during development. Protocol findings may be incomplete or device-specific;
unverified behavior should be treated cautiously and checked against compatible
hardware where possible and reported through an issue in case of discrepancies.

## License and trademarks

Ferroli Connect Cloud is distributed under the [MIT License](LICENSE).

## Disclaimer

Ferroli, Ferroli Connect, Topband, and MXCHIP are trademarks or registered trademarks of their respective owners.

Ferroli Connect Cloud is an independent, community-developed, open-source project. It is not affiliated with, endorsed by, sponsored by, or officially associated with Ferroli, Topband, MXCHIP, or any of their subsidiaries.

All trademarks, logos, product names, and brand names mentioned in this project are the property of their respective owners and are used solely for identification and compatibility purposes.

The use of these trademarks does not imply any partnership, endorsement, or authorization by their respective owners.

Contributors and Maintainers of this project are not responsible for any issues, damages, or liabilities to Humans and Things
that may arise from the use of this Integration. Users are advised to exercise caution and follow the official documentation
and guidelines provided by Ferroli, Professional Technicians, and other relevant parties when using this integration.

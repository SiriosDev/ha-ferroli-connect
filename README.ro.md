<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</div>
<br>
<div align="center">

[![Cea mai recentă versiune](https://img.shields.io/github/v/release/SiriosDev/ha-ferroli-connect?label=release&style=for-the-badge)][RELEASE_URL]
[![Licență](https://img.shields.io/github/license/SiriosDev/ha-ferroli-connect?style=for-the-badge)][LICENSE_URL]
[![Compatibil cu Home Assistant 2026.12](https://img.shields.io/badge/Home%20Assistant-2026.12-blue?style=for-the-badge)][HA_URL]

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

# Ferroli Connect pentru Home Assistant

[🇬🇧English](README.md) | [🇪🇦Español](README.es.md) | [🇮🇹Italiano](README.it.md) | [🇫🇷Français](README.fr.md) | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | 🇷🇴Română

> Mulțumiri speciale lui [@netcraker01](https://github.com/netcraker01) pentru crearea integrării originale și pentru bazele puse acestui proiect.

**Conectează centrala și termostatele Ferroli Connect la Home Assistant: verifică temperaturile și stările, gestionează valorile setate și, opțional, trimite programe săptămânale.**

## Ce poți face

Conectează contul Ferroli Connect la Home Assistant pentru a consulta
informațiile centralei și termostatelor într-un singur loc:

- monitorizează și modifică temperaturile camerei și ale apei sau starea
  termostatului;
  - inclusiv activitatea și modularea arzătorului, precum și codurile de
    eroare cu descrieri;
- consultă și editează programele săptămânale printr-un panou dedicat sau un
  card de dashboard.

> [!TIP]
>
> Valorile indicate sunt doar orientative; consultați întotdeauna specificațiile
> tehnice ale echipamentului și instrucțiunile producătorului.
> Funcțiile disponibile pot varia în funcție de datele furnizate de cazan.

## Instalare

Ai nevoie de Home Assistant și de un cont Ferroli Connect cu cel puțin un
dispozitiv vizibil în aplicație. Home Assistant trebuie să poată accesa
serviciile Ferroli Connect. Integrarea a fost testată cu Home Assistant Core
2026.10.x; momentan nu este declarată o versiune minimă.

### 1. Instalează din Marketplace

1. Deschide **Marketplace** în Home Assistant.
2. Caută **Ferroli Connect**.
3. Deschide pagina integrării și selectează **Instalează**.
4. Urmează instrucțiunile pentru a finaliza configurarea sau a reporni Home Assistant.

Dacă nu apare, adaugă
`https://github.com/SiriosDev/ha-ferroli-connect` în
**Marketplace → Adaugă prin link**.
Apoi descarcă Ferroli Connect și, dacă este necesar, repornește Home Assistant.

### 2. Instalează prin HACS (2026.11 și versiunile anterioare)

Dacă Ferroli Connect nu este disponibil în Marketplace, poți folosi HACS:

1. Deschide **HACS → Integrări → Explorează și descarcă**.
2. Caută **Ferroli Connect**, deschide pagina și selectează **Descarcă**.
3. Repornește Home Assistant.

Dacă nu apare, adaugă
`https://github.com/SiriosDev/ha-ferroli-connect` în
**HACS → ⋮ → Depozite personalizate**, selectând categoria
**Integrare**. Apoi descarcă Ferroli Connect și repornește Home Assistant.

### 3. Instalare manuală

1. Descarcă cea mai recentă versiune din
   [GitHub Releases](https://github.com/SiriosDev/ha-ferroli-connect/releases/latest).
2. În directorul de configurare Home Assistant (cel care conține
   `configuration.yaml`), creează `custom_components` dacă nu există.
3. Copiază folderul `custom_components/ferroli_connect` din fișierele
   descărcate în acel director. Calea finală trebuie să fie
   `custom_components/ferroli_connect/manifest.json`.
4. Repornește Home Assistant.

Pentru a actualiza o instalare manuală, înlocuiește folderul integrării cu
folderul din versiunea nouă și repornește Home Assistant.

## Configurare

1. Accesează **Setări → Dispozitive și servicii → Adaugă integrare**.
2. Caută **Ferroli Connect** și introdu numele de utilizator și parola
   contului.
3. Selectează dispozitivul pe care dorești să îl adaugi.
4. Opțional, selectează modelul centralei pentru informații despre codurile
   de eroare.

Parola este folosită pentru autentificare și nu este stocată. Home Assistant
stochează numele de utilizator și un token de acces pentru a menține
conexiunea. Protejează configurația Home Assistant și copiile de siguranță.

Dacă tokenul expiră, Home Assistant îți va solicita să te autentifici din nou.
Introdu datele contului Ferroli Connect pentru a reînnoi conexiunea.

## Funcționalități

### Monitorizare

Integrarea creează entități de monitorizare pe baza datelor raportate de
gateway, centrală și termostate. Unele citiri depind de model sau apar numai
când dispozitivul raportează o valoare validă.

| Entitate                          | Informațiile raportate                                                                                                                                                              | Depinde de dispozitiv |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- |
| Termostat de cameră               | Temperatura actuală și cea țintă a camerei și stări: `Off` (prin `State` al entității **Climate**) și `Manual`, `Vacation` sau `Schedule` (prin `Preset` al entității **Climate**). | ❌                    |
| Temperatura camerei               | Temperatura actuală raportată de fiecare termostat.                                                                                                                                 | ❌                    |
| Temperatura apei pentru încălzire | Temperatura actuală a apei pentru încălzire.                                                                                                                                        | ❌                    |
| Temperatura apei calde menajere   | Temperatura actuală a apei calde menajere.                                                                                                                                          | ❌                    |
| Activitatea arzătorului           | Indică dacă arzătorul este aprins.                                                                                                                                                  | ❌                    |
| Modularea arzătorului             | Modularea arzătorului, în procente.                                                                                                                                                 | ✔️                    |
| Activitatea apei pentru încălzire | Indică dacă activitatea apei pentru încălzire este activă.                                                                                                                          | ✔️                    |
| Activitatea apei calde menajere   | Indică dacă activitatea ACM este activă.                                                                                                                                            | ✔️                    |
| Presiunea apei                    | Presiunea în bar, atunci când este raportată. (Dezactivată implicit.)                                                                                                               | ✔️                    |
| Eroare centrală                   | Indicator de eroare cu un cod și, dacă este disponibilă, o scurtă descriere a anomaliei, cauzei și soluției posibile. [⚠️](#informații-despre-erorile-centralei)                    | ✔️                    |
| Mod iarnă/vară                    | Vară, Iarnă sau Off (numai dacă dispozitivul acceptă această funcție).                                                                                                              | ✔️                    |
| Diagnosticare dispozitiv          | Identificatori, versiuni, semnal și alte metadate pentru gateway, centrală și termostat, când sunt furnizate. (Dezactivată implicit.)                                               | ✔️                    |

### Comenzi

> [!WARNING]
>
> Comenzile sunt create numai dacă autorizația corespunzătoare este activată
> în timpul configurării sau în opțiunile integrării. Consultă
> [Comenzile necesită autorizarea ta explicită](#comenzile-necesită-autorizarea-ta-explicită)
> pentru permisiuni și intervalele acceptate.

| Comandă                                        | Funcție                                                                                                                                      |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Termostat de cameră                            | Setează temperatura țintă și modul prin Off (**Mode** al entității Climate), Manual, Vacation și Schedule (**Preset** al entității Climate). |
| Temperatura țintă a apei pentru încălzire      | Setează temperatura țintă a apei pentru încălzire a centralei între 25–85 °C, în pași de 1 °C.                                               |
| Temperatura țintă a apei calde menajere        | Setează temperatura țintă ACM a centralei între 30–65 °C, în pași de 1 °C.                                                                   |
| Program săptămânal                             | Editează și trimite programele termostatului prin panou, cardul de dashboard sau acțiunile de mai jos.                                       |
| Temperaturile programului/zonelor de încălzire | Setează temperaturile Frost, Economy și Comfort între 5–35 °C, în pași de 0,5 °C.                                                            |

Releul intern al centralei nu este disponibil pentru control direct prin
Connect™. Această comandă nu este oferită.

În funcție de modul în care gateway-ul gestionează o comandă, aceasta poate fi
livrată fără a fi aplicată. Pentru schimbări importante, precum programele sau
temperaturile apei, verifică rezultatul după următoarea actualizare prin
interogare sau reîncarcă integrarea. Pentru programe poți folosi și butonul de
reîmprospătare din card sau panou.

#### Program săptămânal

| Detalii despre program    | Comportament                                                                                                     |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Săptămână și intervale    | Șapte zile, începând cu duminica, cu 48 de intervale de câte o jumătate de oră pe zi.                            |
| Temperaturile programului | `1` = T1/Frost, `2` = T2/Economy și `3` = T3/Comfort. Temperaturile celor trei niveluri se configurează separat. |
| Trimitere                 | Trimiterea întregii săptămâni necesită toate cele șapte zile.                                                    |

##### Card și panou

După activarea trimiterii programelor, deschide **Connect Schedule** din bara
laterală Home Assistant sau adaugă cardul personalizat într-un dashboard.
Cardul poate urmări un anumit termostat.

```yaml
type: custom:ferroli-weekly-schedule
title: Heating schedule # optional
entity: sensor.thermostat_program_temperature # optional; select in the visual editor
show_temperatures: false # optional; defaults to true
show_title: false # optional; defaults to true
# device_id: "0123ABCD" # legacy fallback for existing dashboards; prefer entity
```

| Opțiune YAML                       | Obligatorie | Descriere                                                                                                                                                             |
| ---------------------------------- | ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`                             | Da          | Trebuie să fie `custom:ferroli-weekly-schedule`.                                                                                                                      |
| `title`                            | Nu          | Schimbă titlul cardului.                                                                                                                                              |
| `show_title`                       | Nu          | Afișează titlul cardului. Valoarea implicită este `true`; această opțiune nu afectează bara de titlu a panoului.                                                      |
| `entity`                           | Nu          | Selectează senzorul temperaturii programate a unui termostat. Dacă este setat, selectorul de termostat din card este ascuns; se poate alege și în editorul vizual.    |
| `device_id`                        | Nu          | Alternativă veche pentru dashboarduri existente. Pentru carduri noi, este preferat `entity`.                                                                          |
| `show_temperatures`                | Nu          | Afișează comenzile temperaturilor T1/T2/T3 lângă selectorul zilei. Valoarea implicită este `true`.                                                                    |
| `show_active_slot`                 | Nu          | Evidențiază intervalul activ de jumătate de oră. Este activat implicit; poate fi dezactivat în editorul vizual sau setat la `false`.                                  |
| `t1_color`, `t2_color`, `t3_color` | Nu          | Personalizează culorile T1, T2 și T3. Setează fiecare culoare ca listă RGB (de exemplu `[52, 152, 219]`); dacă sunt omise, se folosesc culorile temei Home Assistant. |
| `active_slot_color`                | Nu          | Setează culoarea de evidențiere a intervalului activ ca listă RGB (de exemplu `[46, 125, 50]`). Dacă este omisă, se folosește culoarea temei Home Assistant.          |

| Funcție card/panou    | Comportament                                                                                                                                              |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Selector de termostat | Alege un termostat prin entitatea sa de program; se ascunde automat când în configurarea cardului este selectat un singur termostat.                      |
| Selector de zi        | Alege o zi a săptămânii, de duminică până sâmbătă; implicit este afișată ziua curentă.                                                                    |
| Comenzi temperatură   | Setează T1/Frost, T2/Economy și T3/Comfort lângă selectorul zilei. Cardul le poate ascunde cu `show_temperatures: false`; panoul le afișează întotdeauna. |
| Editor vizual         | Permite configurarea evidențierii orei active și a culorilor T1/T2/T3 și de evidențiere.                                                                  |
| Bara panoului         | Afișează titlul panoului și un buton de întoarcere; butonul de reîmprospătare rămâne în dreapta.                                                          |
| Reîmprospătare        | Reîmprospătează datele programului.                                                                                                                       |
| Editare program       | Modifică intervalele de jumătate de oră folosind **T1 – Frost**, **T2 – Economy** sau **T3 – Comfort**. Trage și fă clic pe zone pentru a le modifica.    |
| Editare temperatură   | Modifică temperatura pentru **T1 – Frost**, **T2 – Economy** sau **T3 – Comfort**.                                                                        |

##### Acțiuni

Aceste servicii cu răspuns sunt disponibile când este activată trimiterea
programelor. Selectează dispozitivul termostatului în Home Assistant; valorile
programului folosesc `1` pentru T1, `2` pentru T2 și `3` pentru T3.

| Serviciu                            | Câmpuri și comportament                                                                                                                                |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `ferroli_connect.set_schedule`      | Necesită liste pentru toate cele șapte zile, fiecare cu exact 48 de valori (`1`, `2` sau `3`). Trimite programul complet.                              |
| `ferroli_connect.set_schedule_slot` | Necesită o zi, un index inițial al intervalului (`0`–`47`) și o valoare (`1`–`3`). Indexul final inclusiv este opțional și modifică întregul interval. |
| `ferroli_connect.read_schedule`     | Citește o zi selectată sau întregul program săptămânal. Timeoutul opțional este 1–120 de secunde (implicit 10).                                        |

##### `ferroli_connect.set_schedule`

| Câmp                | Obligatoriu | Descriere                                                                                                                                                                                                                 |
| ------------------- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Dispozitiv țintă    | Da          | Selectează dispozitivul termostatului în Home Assistant.                                                                                                                                                                  |
| `sunday`–`saturday` | Da          | Furnizează liste pentru toate cele șapte zile. Fiecare listă trebuie să conțină exact 48 de valori de jumătate de oră: `1` pentru T1/Frost, `2` pentru T2/Economy sau `3` pentru T3/Comfort, în ordinea duminică–sâmbătă. |

Exemplu:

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

| Câmp             | Obligatoriu | Descriere                                                                                           |
| ---------------- | ----------- | --------------------------------------------------------------------------------------------------- |
| Dispozitiv țintă | Da          | Selectează dispozitivul termostatului în Home Assistant.                                            |
| `day`            | Da          | Ziua de modificat: `sunday`, `monday`, `tuesday`, `wednesday`, `thursday`, `friday` sau `saturday`. |
| `start_time`     | Da          | Indexul intervalului de jumătate de oră între `0` și `47`; de exemplu, `13` înseamnă 06:30.         |
| `end_time`       | Nu          | Index final inclusiv opțional între `0` și `47`.                                                    |
| `value`          | Da          | Nivelul de temperatură: `1` pentru T1/Frost, `2` pentru T2/Economy sau `3` pentru T3/Comfort.       |

Exemplu:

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

Serviciul utilizează un program valid cunoscut pentru ziua respectivă. Dacă
nu există o valoare de bază, citește ziua înainte de a modifica intervalul
solicitat.

### Informații despre erorile centralei

Cataloagele de coduri de eroare sunt opționale. În fluxul de configurare,
selectorul afișează centralele disponibile ca
`<producător> - <numele centralei>`.

<details>
<summary>Ferroli</summary>

- [Bluehelix Alpha C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_alpha_c.json)
- ⚠️⚠️ **Nu testat pe centrale reale, dar ar trebui să funcționeze** ⚠️⚠️
- [Atlas D](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d.json)
- [Atlas D Eco 30 42 K 100 130 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_30_42_k_100_130_unit.json)
- [Atlas D Eco 56 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_56_unit.json)
- [Atlas D Eco Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_si_unit.json)
- [Atlas D Eco Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_unit.json)
- [Bluehelix Hitech B 34 K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_b_34_k_50.json)
- [Bluehelix Hitech Rrt C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json)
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
- ⚠️⚠️ **Nu testat pe centrale reale, poate nu funcționează corect** ⚠️⚠️
- [Force W](custom_components/ferroli_connect/error_codes/Ferroli/force_w.json)
- [Mach](custom_components/ferroli_connect/error_codes/Ferroli/mach.json)
- [Opera](custom_components/ferroli_connect/error_codes/Ferroli/opera.json)

</details>

> [!WARNING]
>
> Descrierile sunt orientative, nu reprezintă un diagnostic. Consultă
> întotdeauna manualele oficiale ale centralei și gateway-ului și/sau un
> tehnician calificat. Confirmarea unei reparații în Home Assistant doar
> închide notificarea; nu trimite o comandă centralei și nu verifică dacă
> defecțiunea a fost remediată.

<details>
<summary>Contribuie la un catalog de coduri de eroare</summary>

Ai un model de centrală care nu apare în listă? Ajută la extinderea
cataloagelor contribuind cu un fișier JSON conform structurii unui
[catalog existent](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json),
inclusiv câmpul rădăcină `name` și secțiunile localizate `definitions`,
`extras` și `codes`. Adaugă-l într-un folder cu numele producătorului;
selectorul descoperă automat cataloagele. Deschide un pull request cu
catalogul; dacă ai nevoie de ajutor, deschide un
[issue](https://github.com/SiriosDev/ha-ferroli-connect/issues).
Consultă [ghidul pentru contribuții](CONTRIBUTING.md) pentru cerințele privind
structura, sursele și verificarea.

</details>

## Comenzile necesită autorizarea ta explicită

Având în vedere natura acestor comenzi și impactul pe care îl pot avea asupra
sistemului, este necesară autorizarea explicită înainte de utilizare.
Adăugarea integrării activează doar citirile. **Nicio comandă nu este
autorizată automat.** În timpul configurării dispozitivului, bifează explicit
fiecare opțiune dorită sau activeaz-o ulterior din
**Setări → Dispozitive și servicii → Ferroli Connect → Configurează**. Cele
trei permisiuni sunt independente:

- **„Am înțeles, activează controlul termostatului”** — adaugă comenzile
  pentru temperatura și modul termostatului de cameră.
- **„Am înțeles, activează controlul temperaturilor țintă ale centralei”** —
  adaugă comenzile pentru temperaturile țintă ale apei pentru încălzire și
  apei calde menajere.
- **„Am înțeles, activează trimiterea programului și a temperaturilor
  T1/T2/T3”** — adaugă comenzile pentru temperaturile programului, editorul
  și trimiterea programului.

Dacă o opțiune nu este bifată, comenzile corespunzătoare nu sunt create. Poți
schimba aceste setări ulterior din **Configurează**.

Controlul termostatului acceptă **Heat/Off** și presetările **Manual**,
**Vacation** și **Schedule**.

Intervale acceptate pentru temperaturile setate:

- apă pentru încălzire: **25–85 °C**, în pași de 1 °C;
- apă caldă menajeră: **30–65 °C**, în pași de 1 °C;
- temperatura țintă a camerei: **5–35 °C**, în pași de 0,5 °C;
- temperaturi program T1/T2/T3: **5–35 °C**, în pași de 0,5 °C.

## Confidențialitate și limitări

- Integrarea comunică cu serviciile cloud Ferroli Connect; nu este necesară
  configurarea unui broker MQTT local.
- Integrarea se conectează la aceleași servere ca aplicația Ferroli Connect.
  La fel ca aplicația, depinde direct de o conexiune la Internet către aceste
  servicii. Dacă ai cunoștințele tehnice și echipamentul necesar pentru a
  realiza o redirecționare DNS, poți folosi această alternativă locală:

  [![Repository GitHub al alternativei locale](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)

  [![Link direct către alternativa locală din Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- Parola nu este stocată, însă tokenul de acces este. Protejează fișierele și
  copiile de siguranță Home Assistant.
- Este un proiect comunitar; nu au fost verificate toate combinațiile de
  centrală, termostat și firmware.
- Controlul releului centralei și consultarea istoricului alarmelor nu sunt
  disponibile.
- Interfața Home Assistant este tradusă în engleză, spaniolă, italiană,
  greacă, poloneză și română.

Pentru detalii despre servicii, limitele protocolului și instrucțiunile de
testare, consultă [referința tehnică](docs/TECHNICAL.md) (în engleză).

## Depanare

- **Date de autentificare incorecte:** verifică numele de utilizator și parola
  Ferroli Connect, apoi încearcă din nou. Dacă integrarea este deja
  configurată, finalizează solicitarea de reautentificare din Home Assistant.
- **Nu s-au găsit dispozitive:** asigură-te că există un dispozitiv
  înregistrat și vizibil în aplicația Ferroli Connect.
- **Entități indisponibile:** verifică accesul la Internet al Home Assistant
  și accesibilitatea dispozitivului prin Ferroli Connect. Disponibilitatea
  poate varia în funcție de datele raportate de dispozitiv.
- **O comandă este respinsă:** verifică dacă opțiunea de control relevantă
  este activă.

Pentru a raporta o problemă, deschide o
[sesizare GitHub](https://github.com/SiriosDev/ha-ferroli-connect/issues)
și menționează modelul centralei și versiunile Home Assistant și ale
integrării. Elimină parolele, tokenurile și datele de autentificare din
jurnale înainte de a le distribui. Alege formularul de issue potrivit și
consultă [ghidul pentru contribuții](CONTRIBUTING.md) înainte de a deschide un
pull request.

## Utilizarea AI

Etapa de inginerie inversă pentru această integrare a fost realizată în
întregime cu ajutorul AI și fără supraveghere umană dedicată. AI a fost
folosită și pentru cercetarea surselor și documentației, redactarea mesajelor
de commit și asistarea scrierii codului în timpul dezvoltării. Constatările
despre protocol pot fi incomplete sau specifice anumitor dispozitive;
comportamentele neverificate trebuie tratate cu prudență, verificate cu
hardware compatibil atunci când este posibil și raportate printr-un issue
dacă există discrepanțe.

## Licență și mărci comerciale

Ferroli Connect Cloud este distribuit sub [licența MIT](LICENSE).

## Declarație de declinare a responsabilității

Ferroli, Ferroli Connect, Topband și MXCHIP sunt mărci comerciale sau mărci înregistrate ale proprietarilor respectivi.

Ferroli Connect Cloud este un proiect independent, open-source, dezvoltat de comunitate. Nu este afiliat, aprobat, sponsorizat sau asociat oficial cu Ferroli, Topband, MXCHIP ori cu filialele acestora.

Toate mărcile comerciale, siglele, numele de produse și mărcile menționate în acest proiect sunt proprietatea deținătorilor respectivi și sunt folosite exclusiv în scopuri de identificare și compatibilitate.

Utilizarea acestor mărci comerciale nu implică un parteneriat, o susținere sau o autorizare din partea proprietarilor respectivi.

Contribuitorii și administratorii acestui proiect nu sunt responsabili pentru probleme, daune sau obligații față de persoane ori bunuri care pot apărea ca urmare a utilizării integrării. Utilizatorii sunt sfătuiți să fie precauți și să urmeze documentația și îndrumările oficiale furnizate de Ferroli, de tehnicieni profesioniști și de alte părți relevante atunci când folosesc integrarea.

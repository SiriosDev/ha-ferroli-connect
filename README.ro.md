<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</p>

# Ferroli Connect pentru Home Assistant

[🇬🇧English](README.md) | [🇪🇦Español](README.es.md) | [🇮🇹Italiano](README.it.md) | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | 🇷🇴Română

<p align="center">Conectează centrala și termostatele Ferroli Connect la Home Assistant: consultă temperaturile și starea, gestionează valorile setate și, opțional, trimite programe săptămânale.</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?label=release" alt="Cea mai recentă versiune">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="Licență MIT">
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.10-blue" alt="Testat cu Home Assistant 2026.10">
</p>

> **Integrare comunitară neoficială.** Proiectul nu este creat, aprobat,
> recomandat sau susținut de Ferroli și nu este afiliat companiei. Ferroli și
> toate celelalte nume de produse, sigle și mărci comerciale aparțin
> proprietarilor respectivi. Compatibilitatea depinde de dispozitive și de
> datele disponibile prin Ferroli Connect.

## Ce poți face

Conectează contul Ferroli Connect la Home Assistant pentru a consulta într-un
singur loc informațiile centralei și termostatelor:

- verifică temperatura camerei și starea termostatului;
- consultă temperaturile apei pentru încălzire și apă caldă menajeră,
  activitatea și starea de eroare a centralei;
- reglează valorile setate ale termostatului și centralei după activarea
  comenzilor;
- consultă și editează programele săptămânale dintr-un panou și un card
  dedicate.

Citirile sunt informative, iar funcțiile disponibile depind de datele oferite
de sistem și de serviciul cloud. Controlul pornirii sau opririi releului
centralei nu este disponibil.

## Instalare

Ai nevoie de Home Assistant și de un cont Ferroli Connect cu cel puțin un
dispozitiv vizibil în aplicație. Home Assistant trebuie să poată accesa
serviciile Ferroli Connect. Integrarea a fost testată cu Home Assistant Core
2026.10.x; nu este declarată încă o versiune minimă.

### 1. Instalează din Marketplace

1. Deschide **Marketplace** în Home Assistant.
2. Caută **Ferroli Connect**.
3. Deschide pagina integrării și selectează **Instalează**.
4. Urmează instrucțiunile afișate pentru a finaliza instalarea sau a reporni
   Home Assistant.

Dacă integrarea nu apare, adaugă
`https://github.com/netcraker01/ha-ferroli-connect` în
**HACS → Adaugă prin link**.
Apoi descarcă Ferroli Connect și, dacă este necesar, repornește Home Assistant.

### 2. Instalează prin HACS (2026.11 și versiuni anterioare)

Dacă Ferroli Connect nu este disponibil în Marketplace, poți folosi HACS:

1. Deschide **HACS → Integrări → Explorează și descarcă**.
2. Caută **Ferroli Connect**, deschide pagina și selectează **Descarcă**.
3. Repornește Home Assistant.

Dacă integrarea nu apare, adaugă
`https://github.com/netcraker01/ha-ferroli-connect` în
**HACS → ⋮ → Depozite personalizate** și selectează categoria
**Integrare**. Apoi descarcă Ferroli Connect și repornește Home Assistant.

### 3. Instalare manuală

1. Descarcă cea mai recentă versiune din
   [GitHub Releases](https://github.com/netcraker01/ha-ferroli-connect/releases/latest).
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

Fără activarea comenzilor, Home Assistant poate afișa temperatura și starea
termostatului, temperaturile apei pentru încălzire și apă caldă menajeră,
activitatea încălzirii și a arzătorului, presiunea apei, modularea încălzirii
și modul Vară/Iarnă, dacă este raportat de dispozitiv. Unele citiri și entități
de diagnostic depind de datele modelului.

### Cataloage de erori ale centralei

Sunt disponibile cataloage opționale pentru modelele:

- [BLUEHELIX HITECH RRT C](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.pdf)
- [BLUEHELIX ALPHA C](custom_components/ferroli_connect/error_codes/bluehelix_alpha_c.pdf)
- [BLUEHELIX HITECH RRT K 50](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_k_50.pdf)
- [BLUEHELIX THETA 24 C](custom_components/ferroli_connect/error_codes/bluehelix_theta_24_c.pdf)

Descrierile sunt orientative, nu reprezintă un diagnostic. Consultă
întotdeauna manualul oficial al centralei și un tehnician calificat.
Confirmarea unei reparații în Home Assistant doar închide notificarea; nu
trimite comenzi centralei și nu verifică dacă defecțiunea a fost remediată.

<details>
<summary>Contribuie la catalogul codurilor de eroare</summary>

Ai un model de centrală care nu apare în listă? Ajută-ne să extindem
cataloagele contribuind cu un fișier JSON care urmează structura unui
[catalog existent](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.json),
cu secțiunile localizate `definitions`, `extras` și `codes`. Deschide un pull
request cu catalogul și înregistrează modelul în
[`const.py`](custom_components/ferroli_connect/const.py); dacă ai nevoie de
ajutor, deschide un [issue](https://github.com/netcraker01/ha-ferroli-connect/issues).
</details>

## Comenzile necesită autorizarea ta explicită

Adăugarea integrării activează doar citirile. **Nicio comandă nu este
autorizată automat.** În timpul configurării dispozitivului, bifează explicit
fiecare opțiune dorită sau activeaz-o ulterior din
**Setări → Dispozitive și servicii → Ferroli Connect → Configurează**. Cele
trei permisiuni sunt independente:

- **„Am înțeles, activează controlul termostatului”** — adaugă comenzile
  pentru temperatura și modul termostatului camerei. Home Assistant așteaptă o
  citire actualizată care corespunde comenzii.
- **„Am înțeles, activează controlul temperaturilor țintă ale centralei”** —
  adaugă comenzile pentru temperaturile țintă ale apei de încălzire și ale
  apei calde menajere. Home Assistant așteaptă confirmarea prin telemetrie.
- **„Am înțeles, activează trimiterea programului și temperaturilor T1 / T2 /
  T3”** — adaugă temperaturile nivelurilor programului, editorul și trimiterea
  programului. Rezultatul este raportat ca **trimis**, dar nu confirmă că
  termostatul a salvat sau aplicat modificarea.

Dacă lași o opțiune nebifată, comenzile corespunzătoare nu sunt create. Poți
schimba opțiunile mai târziu din **Configurează**; Home Assistant va reîncărca
integrarea după salvare.

Controlul termostatului acceptă modurile **Heat/Off** și presetările
**Manual**, **Vacanță** și **Programare**. Unele modificări necesită ca
termostatul să raporteze o stare cunoscută și o valoare manuală salvată.

Intervale acceptate:

- apă pentru încălzire: **25–85 °C**, în pași de 1 °C;
- apă caldă menajeră: **30–65 °C**, în pași de 1 °C;
- temperatura țintă a camerei: **5–35 °C**, în pași de 0,5 °C;
- temperaturi program T1/T2/T3: **5–35 °C**, în pași de 0,5 °C.

## Program săptămânal

Activează **„Am înțeles, activează trimiterea programului și temperaturilor T1
/ T2 / T3”** în opțiunile integrării. Apoi poți deschide panoul din bara
laterală sau poți adăuga cardul în dashboard. Cardul are un **editor vizual**
cu titlu opțional și selector pentru entitatea senzorului de program. Îl poți
configura și în YAML:

```yaml
type: custom:ferroli-weekly-schedule
title: Program de încălzire # opțional
entity: sensor.thermostat_program_temperature # opțional; poate fi selectată și în editorul vizual
# device_id: "0123ABCD" # compatibilitate cu cardurile vechi; folosește entity pentru cele noi
```

`type` este obligatoriu. `title` schimbă titlul cardului. `entity` selectează
senzorul temperaturii programate a unui termostat; când este setat, selectorul
termostatului din card este ascuns. Ambele câmpuri opționale sunt disponibile
în editorul vizual. Dashboardurile existente pot păstra câmpul vechi
`device_id`.

Alege un termostat și o zi, actualizează citirile și editează intervalele de
jumătate de oră. Nivelurile sunt **T1 – Antiîngheț**, **T2 – Economic** și
**T3 – Confort**.

Integrarea citește programele și temperaturile T1/T2/T3 prin interogarea
periodică. Sunt afișate numai zilele returnate de termostat; pentru a trimite
toată săptămâna trebuie să fie disponibile toate cele șapte zile. Dacă nu este
încă disponibil un program, editorul pornește cu T2/Economic pentru toate
intervalele; **programul nu este trimis până când nu îl confirmi**.

O trimitere reușită confirmă doar publicarea mesajului, nu faptul că termostatul
a salvat sau aplicat modificarea. Când este afișată, valoarea trimisă este
marcată **trimisă / neconfirmată**. Indicatoarele locale de trimitere se pierd
la reîncărcarea integrării; interogarea continuă să furnizeze citirile
dispozitivului.

## Confidențialitate și limitări

- Integrarea comunică cu serviciile cloud Ferroli Connect; nu este necesară
  configurarea unui broker MQTT local.
- Această integrare se conectează la aceleași servere ca aplicația Ferroli
  Connect. La fel ca aplicația, funcționarea sa depinde direct de conexiunea
  la Internet către aceste servicii. Dacă ai cunoștințele tehnice și
  hardware-ul necesar pentru a executa o redirecționare DNS, poți folosi această
  alternativă locală:

  [![Repository GitHub al Alternativei Locale](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)
  [![Link direct al Alternativei Locale în Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- Parola nu este stocată, însă tokenul de acces este. Protejează fișierele și
  copiile de siguranță Home Assistant.
- Este un proiect comunitar; nu au fost verificate toate combinațiile de
  centrală, termostat și firmware.
- Programele și temperaturile T1/T2/T3 sunt citite periodic, dar trimiterea
  unei modificări nu confirmă singură salvarea acesteia de către dispozitiv.
- Controlul releului centralei și consultarea istoricului alarmelor nu sunt
  disponibile.
- Interfața Home Assistant este tradusă în engleză, spaniolă, italiană,
  greacă, poloneză și română.

Pentru detalii despre servicii, limitele protocolului și teste, consultă
[referința tehnică](docs/TECHNICAL.md) (în engleză).

## Depanare

- **Date de autentificare incorecte:** verifică numele de utilizator și parola
  Ferroli Connect și încearcă din nou. Dacă integrarea este deja configurată,
  finalizează solicitarea de reautentificare din Home Assistant.
- **Nu s-au găsit dispozitive:** asigură-te că există un dispozitiv
  înregistrat și vizibil în aplicația Ferroli Connect.
- **Entități indisponibile:** verifică accesul la Internet al Home Assistant
  și accesibilitatea dispozitivului prin Ferroli Connect. Disponibilitatea
  depinde de datele furnizate de dispozitiv.
- **O comandă este respinsă:** verifică dacă opțiunea de control este activă.
  Termostatul poate necesita și o stare cunoscută și o valoare manuală
  salvată.
- **Program incomplet:** actualizează citirile termostatului. Zilele lipsă nu
  sunt completate automat; toate cele șapte trebuie să fie disponibile pentru
  trimiterea săptămânii.

Pentru a raporta o problemă, deschide o
[sesizare GitHub](https://github.com/netcraker01/ha-ferroli-connect/issues) și
menționează modelul centralei și versiunile Home Assistant și ale integrării.
Elimină parolele, tokenurile și datele de autentificare din jurnale înainte de
a le distribui.

## Licență și mărci comerciale

Distribuită conform [licenței MIT](LICENSE). Ferroli și toate celelalte nume
de produse, sigle și mărci comerciale menționate aparțin proprietarilor
respectivi.

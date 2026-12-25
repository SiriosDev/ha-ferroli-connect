<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</div>
<br>
<div align="center">

[![Ultima Release](https://img.shields.io/github/v/release/SiriosDev/ha-ferroli-connect?label=release&style=for-the-badge)][RELEASE_URL]
[![Licenza](https://img.shields.io/github/license/SiriosDev/ha-ferroli-connect?style=for-the-badge)][LICENSE_URL]
[![Funziona con Home Assistant 2026.12](https://img.shields.io/badge/Home%20Assistant-2026.12-blue?style=for-the-badge)][HA_URL]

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

# Ferroli Connect per Home Assistant

[🇬🇧English](README.md) | [🇪🇦Español](README.es.md) | 🇮🇹Italiano | [🇫🇷Français](README.fr.md) | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | [🇷🇴Română](README.ro.md)

> Un ringraziamento speciale a [@netcraker01](https://github.com/netcraker01), che ha creato l'integrazione originale e posto le basi per questo progetto.

**Porta la caldaia e i termostati Ferroli Connect in Home Assistant: controlla temperature e stati, gestisci i setpoint e, se vuoi, invia programmi settimanali.**

## Cosa puoi fare

Collega il tuo account Ferroli Connect a Home Assistant per consultare in un
unico posto le informazioni della caldaia e dei termostati:

- controlla e modifica le temperature ambiente e dell'acqua oppure lo stato
  del termostato;
  - incluse l'attività e la modulazione del bruciatore e i codici di errore
    con descrizioni;
- visualizza e modifica i programmi settimanali tramite un pannello dedicato
  o una scheda dashboard.

> [!TIP]
>
> Le letture sono solo indicative, fai sempre riferimento all'hardware reale e
> alle istruzioni del produttore. Le funzionalità disponibili possono variare in
> base ai dati comunicati dalla caldaia.

## Installazione

Servono Home Assistant e un account Ferroli Connect con almeno un dispositivo
visibile nell'app. Home Assistant deve poter raggiungere i servizi Ferroli
Connect. L'integrazione è stata testata con Home Assistant Core 2026.10.x;
al momento non è dichiarata una versione minima.

### 1. Installa dal Marketplace

1. Apri **Marketplace** in Home Assistant.
2. Cerca **Ferroli Connect**.
3. Apri la scheda dell'integrazione e seleziona **Installa**.
4. Segui le istruzioni per completare la configurazione o riavviare Home Assistant.

Se non è presente, aggiungi
`https://github.com/SiriosDev/ha-ferroli-connect` da
**Marketplace → Aggiungi da link**.
Scarica quindi Ferroli Connect e, se necessario, riavvia Home Assistant.

### 2. Installa con HACS (2026.11 e versioni precedenti)

Se Ferroli Connect non è disponibile nel Marketplace, puoi usare HACS:

1. Apri **HACS → Integrazioni → Esplora e scarica**.
2. Cerca **Ferroli Connect**, apri la relativa pagina e seleziona **Scarica**.
3. Riavvia Home Assistant.

Se non è presente, aggiungi
`https://github.com/SiriosDev/ha-ferroli-connect` da
**HACS → ⋮ → Repository personalizzati**, scegliendo la categoria
**Integrazione**. Scarica quindi Ferroli Connect e riavvia Home Assistant.

### 3. Installazione manuale

1. Scarica l'ultima versione da
   [GitHub Releases](https://github.com/SiriosDev/ha-ferroli-connect/releases/latest).
2. Nella directory di configurazione di Home Assistant (quella che contiene
   `configuration.yaml`), crea `custom_components` se non esiste.
3. Copia la cartella `custom_components/ferroli_connect` dai file scaricati
   in quella directory. Il percorso finale deve essere
   `custom_components/ferroli_connect/manifest.json`.
4. Riavvia Home Assistant.

Per aggiornare un'installazione manuale, sostituisci la cartella
dell'integrazione con quella della nuova versione e riavvia Home Assistant.

## Configurazione

1. Vai in **Impostazioni → Dispositivi e servizi → Aggiungi integrazione**.
2. Cerca **Ferroli Connect** e inserisci nome utente e password del tuo account.
3. Seleziona il dispositivo da aggiungere.
4. Se vuoi, seleziona il modello della caldaia per visualizzare informazioni
   sui codici di errore.

La password viene usata per accedere e non viene memorizzata. Home Assistant
conserva il nome utente e un token di accesso per mantenere la connessione.
Proteggi la configurazione e i backup di Home Assistant.

Se il token scade, Home Assistant ti chiederà di accedere di nuovo. Inserisci
le credenziali Ferroli Connect per rinnovare la connessione.

## Funzionalità

### Monitoraggio

L'integrazione crea entità di monitoraggio basate sui dati comunicati dal
gateway, dalla caldaia e dai termostati. Alcune letture dipendono dal modello
o sono disponibili solo quando il dispositivo comunica un valore valido.

| Entità                            | Dato riportato                                                                                                                                                                               | Dipende dal dispositivo |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------- |
| Termostato ambiente               | Temperatura ambiente attuale, temperatura obiettivo e stati: `Off` (tramite `State` dell'entità **Climate**) e `Manual`, `Vacation` o `Schedule` (tramite `Preset` dell'entità **Climate**). | ❌                      |
| Temperatura ambiente              | Temperatura attuale comunicata da ciascun termostato.                                                                                                                                        | ❌                      |
| Temperatura acqua riscaldamento   | Temperatura attuale dell'acqua di riscaldamento.                                                                                                                                             | ❌                      |
| Temperatura acqua calda sanitaria | Temperatura attuale dell'acqua calda sanitaria.                                                                                                                                              | ❌                      |
| Attività bruciatore               | Indica se il bruciatore è acceso.                                                                                                                                                            | ❌                      |
| Modulazione bruciatore            | Modulazione del bruciatore in percentuale.                                                                                                                                                   | ✔️                      |
| Attività acqua riscaldamento      | Indica se l'attività dell'acqua di riscaldamento è attiva.                                                                                                                                   | ✔️                      |
| Attività acqua calda sanitaria    | Indica se l'attività dell'acqua calda sanitaria è attiva.                                                                                                                                    | ✔️                      |
| Pressione acqua                   | Pressione in bar, se comunicata. (Disattivata per impostazione predefinita.)                                                                                                                 | ✔️                      |
| Errore caldaia                    | Indicatore di errore con codice e, se disponibile, breve descrizione dell'anomalia, della causa e della possibile soluzione. [⚠️](#informazioni-sugli-errori-della-caldaia)                  | ✔️                      |
| Modalità inverno/estate           | Estate, Inverno o Off (solo se supportata dal dispositivo).                                                                                                                                  | ✔️                      |
| Diagnostica dispositivo           | Identificativi, versioni, segnale e altri metadati di gateway, caldaia e termostato, se disponibili. (Disattivata per impostazione predefinita.)                                             | ✔️                      |

### Controlli

> [!WARNING]
>
> I controlli vengono creati solo quando la relativa autorizzazione è abilitata
> durante la configurazione o nelle opzioni dell'integrazione. Consulta
> [I controlli richiedono la tua autorizzazione esplicita](#i-controlli-richiedono-la-tua-autorizzazione-esplicita)
> per permessi e intervalli supportati.

| Controllo                                  | Funzione                                                                                                                                                 |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Termostato ambiente                        | Imposta la temperatura obiettivo e la modalità tramite Off (**Mode** dell'entità Climate), Manual, Vacation e Schedule (**Preset** dell'entità Climate). |
| Obiettivo acqua riscaldamento              | Imposta l'obiettivo dell'acqua di riscaldamento della caldaia da 25–85 °C, a passi di 1 °C.                                                              |
| Obiettivo acqua calda sanitaria            | Imposta l'obiettivo ACS della caldaia da 30–65 °C, a passi di 1 °C.                                                                                      |
| Programma settimanale                      | Modifica e invia programmi del termostato tramite pannello, scheda dashboard o azioni qui sotto.                                                         |
| Temperature programma / zone riscaldamento | Imposta le temperature Antigelo, Economica e Comfort da 5–35 °C, a passi di 0,5 °C.                                                                      |

Il relè interno della caldaia non è controllabile tramite Connect™. Questo
controllo non viene fornito.

A seconda della gestione del comando da parte del gateway, il comando
potrebbe essere consegnato senza essere applicato. Per modifiche importanti,
come programmi o temperature dell'acqua, verifica il risultato dopo il
successivo aggiornamento del polling o ricarica l'integrazione. Per i
programmi puoi anche usare il pulsante di aggiornamento nella scheda o nel
pannello.

#### Programma settimanale

| Dettaglio programma      | Comportamento                                                                                                          |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| Settimana e fasce orarie | Sette giorni, a partire da domenica, con 48 intervalli di mezz'ora al giorno.                                          |
| Temperature programma    | `1` = T1/Antigelo, `2` = T2/Economica e `3` = T3/Comfort. Le temperature delle tre fasce si configurano separatamente. |
| Invio                    | Per inviare l'intera settimana sono necessari tutti e sette i giorni.                                                  |

##### Scheda e pannello

Dopo aver abilitato l'invio dei programmi, apri **Connect Schedule** nella
barra laterale di Home Assistant oppure aggiungi la scheda personalizzata a
una dashboard. La scheda può seguire un termostato specifico.

```yaml
type: custom:ferroli-weekly-schedule
title: Heating schedule # optional
entity: sensor.thermostat_program_temperature # optional; select in the visual editor
show_temperatures: false # optional; defaults to true
show_title: false # optional; defaults to true
# device_id: "0123ABCD" # legacy fallback for existing dashboards; prefer entity
```

| Opzione YAML                       | Obbligatoria | Descrizione                                                                                                                                                                       |
| ---------------------------------- | ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`                             | Sì           | Deve essere `custom:ferroli-weekly-schedule`.                                                                                                                                     |
| `title`                            | No           | Modifica il titolo della scheda.                                                                                                                                                  |
| `show_title`                       | No           | Mostra il titolo della scheda. Il valore predefinito è `true`; l'opzione non modifica la barra del titolo del pannello.                                                           |
| `entity`                           | No           | Seleziona il sensore della temperatura programmata di un termostato. Se impostato, nasconde il selettore del termostato nella scheda; si può scegliere anche nell'editor visuale. |
| `device_id`                        | No           | Compatibilità con dashboard esistenti. Per le nuove schede è preferibile `entity`.                                                                                                |
| `show_temperatures`                | No           | Mostra i controlli delle temperature T1/T2/T3 accanto al selettore del giorno. Il valore predefinito è `true`.                                                                    |
| `show_active_slot`                 | No           | Evidenzia l'intervallo di mezz'ora attivo. Il valore predefinito è `true`; si può disattivare nell'editor visuale o impostare su `false`.                                         |
| `t1_color`, `t2_color`, `t3_color` | No           | Personalizzano i colori T1, T2 e T3. Imposta ciascun colore come lista RGB (per esempio `[52, 152, 219]`); se omessi, vengono usati i colori del tema Home Assistant.             |
| `active_slot_color`                | No           | Imposta il colore di evidenziazione dell'intervallo attivo come lista RGB (per esempio `[46, 125, 50]`). Se omesso, viene usato il colore del tema Home Assistant.                |

| Funzione scheda/pannello | Comportamento                                                                                                                                                                          |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Selettore termostato     | Scegli un termostato tramite la relativa entità programma; si nasconde automaticamente quando la scheda è configurata con un solo termostato.                                          |
| Selettore giorno         | Scegli un giorno della settimana, da domenica a sabato; per impostazione predefinita viene mostrato il giorno corrente.                                                                |
| Controlli temperatura    | Imposta le temperature T1/Antigelo, T2/Economica e T3/Comfort accanto al selettore del giorno. La scheda può nasconderli con `show_temperatures: false`; il pannello li mostra sempre. |
| Editor visuale           | Permette di configurare l'evidenziazione dell'ora attiva e i colori di T1/T2/T3 e dell'evidenziazione.                                                                                 |
| Barra del pannello       | Mostra il titolo del pannello e il pulsante indietro; il pulsante di aggiornamento resta a destra.                                                                                     |
| Aggiorna                 | Aggiorna i dati del programma.                                                                                                                                                         |
| Modifica programma       | Modifica gli intervalli di mezz'ora con **T1 – Antigelo**, **T2 – Economica** o **T3 – Comfort**. Trascina e fai clic sulle zone per modificarle.                                      |
| Modifica temperatura     | Modifica la temperatura di **T1 – Antigelo**, **T2 – Economica** o **T3 – Comfort**.                                                                                                   |

##### Azioni

Questi servizi con risposta sono disponibili quando l'invio dei programmi è
abilitato. Seleziona il dispositivo termostato in Home Assistant; i valori
del programma usano `1` per T1, `2` per T2 e `3` per T3.

| Servizio                            | Campi e comportamento                                                                                                                 |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `ferroli_connect.set_schedule`      | Richiede gli elenchi di tutti e sette i giorni, ciascuno con esattamente 48 valori (`1`, `2` o `3`). Invia il programma completo.     |
| `ferroli_connect.set_schedule_slot` | Richiede giorno, indice iniziale dello slot (`0`–`47`) e valore (`1`–`3`). L'indice finale inclusivo opzionale modifica l'intervallo. |
| `ferroli_connect.read_schedule`     | Legge un giorno selezionato o l'intera settimana. Il timeout facoltativo è 1–120 secondi (predefinito 10).                            |

##### `ferroli_connect.set_schedule`

| Campo               | Obbligatorio | Descrizione                                                                                                                                                                                              |
| ------------------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Dispositivo target  | Sì           | Seleziona il dispositivo termostato in Home Assistant.                                                                                                                                                   |
| `sunday`–`saturday` | Sì           | Fornisci gli elenchi di tutti e sette i giorni. Ognuno deve contenere esattamente 48 valori di mezz'ora: `1` per T1/Antigelo, `2` per T2/Economica o `3` per T3/Comfort, in ordine da domenica a sabato. |

Esempio:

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

| Campo              | Obbligatorio | Descrizione                                                                                          |
| ------------------ | ------------ | ---------------------------------------------------------------------------------------------------- |
| Dispositivo target | Sì           | Seleziona il dispositivo termostato in Home Assistant.                                               |
| `day`              | Sì           | Giorno da modificare: `sunday`, `monday`, `tuesday`, `wednesday`, `thursday`, `friday` o `saturday`. |
| `start_time`       | Sì           | Indice dello slot di mezz'ora da `0` a `47`; ad esempio, `13` corrisponde alle 06:30.                |
| `end_time`         | No           | Indice finale inclusivo facoltativo da `0` a `47`.                                                   |
| `value`            | Sì           | Fascia di temperatura: `1` per T1/Antigelo, `2` per T2/Economica o `3` per T3/Comfort.               |

Esempio:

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

Il servizio usa un programma noto e valido per quel giorno. Se non è
disponibile una base, legge il giorno prima di modificare lo slot richiesto.

### Informazioni sugli errori della caldaia

I cataloghi dei codici di errore sono opzionali.
Nel config flow, il selettore mostra i modelli disponibili come `<produttore> - <nome caldaia>`.

<details>
<summary>Ferroli</summary>

- [Bluehelix Alpha C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_alpha_c.json)
- ⚠️ **Non testato su caldaie reali, ma dovrebbe funzionare** ⚠️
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
- [Silent D Eco 30 Cond K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_k_100_unit.json)
- [Silent D Eco 30 Cond Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_si_unit.json)
- [Silent D Eco 30 Cond Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_unit.json)
- [Silent D Eco 30 K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_k_100_unit.json)
- [Silent D Eco 30 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_si_unit.json)
- [Silent D Eco 30 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_unit.json)
- [Silent D Eco 40 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_40_si_unit.json)
- [Divatech D Ln C](custom_components/ferroli_connect/error_codes/Ferroli/divatech_d_ln_c.json)
- ⚠️ **Non testato su caldaie reali, potrebbe non funzionare correttamente**⚠️
- [Force W](custom_components/ferroli_connect/error_codes/Ferroli/force_w.json)
- [Mach](custom_components/ferroli_connect/error_codes/Ferroli/mach.json)
- [Opera](custom_components/ferroli_connect/error_codes/Ferroli/opera.json)

</details>

> [!WARNING]
>
> Le descrizioni sono indicazioni, non diagnosi. Consulta sempre i manuali
> ufficiali della caldaia e del gateway e/o un tecnico qualificato. Confermare
> una riparazione in Home Assistant chiude solo la notifica: non invia comandi
> alla caldaia né verifica che il guasto sia stato risolto.

<details>
<summary>Contribuisci a un catalogo di codici di errore</summary>

Consulta la [guida ai contributi](CONTRIBUTING.md) per struttura del catalogo,
fonti e verifiche richieste.

Hai un modello di caldaia non presente nell'elenco? Aiuta ad ampliare i
cataloghi contribuendo con un file JSON conforme alla struttura di un
[catalogo esistente](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json),
compresi il campo radice `name` e le sezioni localizzate `definitions`,
`extras` e `codes`. Inseriscilo nella sottocartella del produttore: il
selettore rileva automaticamente i cataloghi. Apri una pull request con il
catalogo; se ti serve aiuto, apri una
[issue](https://github.com/SiriosDev/ha-ferroli-connect/issues).

</details>

## I controlli richiedono la tua autorizzazione esplicita

Per la natura di questi controlli e il possibile impatto sul sistema, è
necessaria un'autorizzazione esplicita prima di poterli usare. Aggiungere
l'integrazione abilita solo le letture. **Nessun controllo viene autorizzato
automaticamente.** Durante la configurazione del dispositivo seleziona
esplicitamente ogni opzione desiderata oppure attivala in seguito da
**Impostazioni → Dispositivi e servizi → Ferroli Connect → Configura**. Le
tre autorizzazioni sono indipendenti:

- **«Ho capito, abilita il controllo del termostato»** — aggiunge i controlli
  di temperatura e modalità del termostato ambiente.
- **«Ho capito, abilita il controllo dei setpoint della caldaia»** — aggiunge
  i controlli obiettivo per acqua di riscaldamento e acqua calda sanitaria.
- **«Ho capito, abilita l'invio del programma e delle temperature T1/T2/T3»**
  — aggiunge i controlli di temperatura del programma, l'editor e l'invio.

Se un'opzione non è selezionata, i relativi controlli non vengono creati. Puoi
modificare queste scelte in seguito da **Configura**.

Il controllo del termostato supporta **Heat/Off** e i preset **Manual**,
**Vacation** e **Schedule**.

Intervalli dei setpoint supportati:

- acqua di riscaldamento: **25–85 °C**, a passi di 1 °C;
- acqua calda sanitaria: **30–65 °C**, a passi di 1 °C;
- obiettivo ambiente: **5–35 °C**, a passi di 0,5 °C;
- temperature programma T1/T2/T3: **5–35 °C**, a passi di 0,5 °C.

## Privacy e limitazioni

- L'integrazione comunica con i servizi cloud Ferroli Connect; non è
  necessario configurare un broker MQTT locale.
- Questa integrazione si connette agli stessi server dell'app Ferroli Connect.
  Come l'app, dipende direttamente da una connessione Internet a tali servizi.
  Se hai le competenze tecniche e l'hardware per eseguire un reindirizzamento
  DNS, puoi usare questa alternativa locale:

  [![Repository GitHub dell'alternativa locale](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)

  [![Link diretto dell'alternativa locale nel Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- La password non viene memorizzata, ma il token di accesso sì. Proteggi i
  file e i backup di Home Assistant.
- È un progetto della community; non sono state verificate tutte le
  combinazioni di caldaia, termostato e firmware.
- Il controllo del relè della caldaia e la consultazione dello storico degli
  allarmi non sono disponibili.
- Le traduzioni dell'interfaccia di Home Assistant sono disponibili in
  inglese, spagnolo, italiano, greco, polacco e rumeno.

Per i dettagli sui servizi, i limiti del protocollo e le istruzioni di test,
consulta la [documentazione tecnica](docs/TECHNICAL.md) (in inglese).

## Risoluzione dei problemi

- **Credenziali non valide:** controlla username e password Ferroli Connect,
  quindi riprova. Se l'integrazione è già configurata, completa la richiesta
  di nuova autenticazione di Home Assistant.
- **Nessun dispositivo trovato:** verifica che l'account abbia un dispositivo
  registrato e visibile nell'app Ferroli Connect.
- **Entità non disponibili:** verifica la connessione Internet di Home
  Assistant e che il dispositivo sia raggiungibile tramite Ferroli Connect.
  La disponibilità può variare in base ai dati comunicati dal dispositivo.
- **Comando rifiutato:** verifica che la relativa opzione di controllo sia
  abilitata.

Per segnalare un problema, apri una
[issue GitHub](https://github.com/SiriosDev/ha-ferroli-connect/issues)
indicando il modello della caldaia e le versioni di Home Assistant e
dell'integrazione. Rimuovi password, token e credenziali dai log prima di
condividerli. Scegli il modulo issue più adatto e consulta la
[guida ai contributi](CONTRIBUTING.md) prima di aprire una pull request.

## Uso dell'IA

La fase di reverse engineering di questa integrazione è stata svolta
interamente con l'assistenza dell'IA e senza supervisione umana dedicata.
L'IA è stata utilizzata anche per ricercare fonti e documentazione, redigere
messaggi di commit e assistere nella scrittura del codice durante lo sviluppo.
I risultati sul protocollo potrebbero essere incompleti o specifici di alcuni
dispositivi; tratta con cautela i comportamenti non verificati, controllali
con hardware compatibile quando possibile e segnala eventuali discrepanze
tramite una issue.

## Licenza e marchi

Ferroli Connect Cloud è distribuito con la [licenza MIT](LICENSE).

## Dichiarazione di non responsabilità

Ferroli, Ferroli Connect, Topband e MXCHIP sono marchi o marchi registrati dei rispettivi proprietari.

Ferroli Connect Cloud è un progetto open source indipendente, sviluppato dalla comunità. Non è affiliato, approvato, sponsorizzato né ufficialmente associato a Ferroli, Topband, MXCHIP o alle rispettive filiali.

Tutti i marchi, loghi, nomi di prodotti e brand citati in questo progetto sono proprietà dei rispettivi titolari e vengono utilizzati esclusivamente a fini di identificazione e compatibilità.

L'uso di questi marchi non implica alcuna partnership, approvazione o autorizzazione da parte dei rispettivi titolari.

I collaboratori e i manutentori del progetto non sono responsabili di problemi, danni o responsabilità verso persone o cose derivanti dall'uso di questa integrazione. Gli utenti sono invitati a prestare attenzione e a seguire la documentazione e le linee guida ufficiali fornite da Ferroli, da tecnici professionisti e da altre parti competenti quando utilizzano questa integrazione.

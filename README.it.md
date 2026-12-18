<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</p>

# Ferroli Connect per Home Assistant

[🇬🇧English](README.md) | [🇪🇦Español](README.es.md) | 🇮🇹Italiano | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | [🇷🇴Română](README.ro.md)

<p align="center">Porta caldaia e termostati Ferroli Connect in Home Assistant: consulta temperature e stati, gestisci i setpoint e, se lo desideri, invia la programmazione settimanale.</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?label=release" alt="Ultima release">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="Licenza MIT">
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.10-blue" alt="Testato con Home Assistant 2026.10">
</p>

> **Integrazione community non ufficiale.** Questo progetto non è prodotto,
> approvato, sponsorizzato o supportato da Ferroli e non è affiliato
> all'azienda. Ferroli e tutti gli altri nomi di prodotto, loghi e marchi
> appartengono ai rispettivi proprietari. La compatibilità dipende dai tuoi
> dispositivi e dai dati disponibili tramite Ferroli Connect.

## Cosa puoi fare

Collega il tuo account Ferroli Connect a Home Assistant per avere in un unico
posto le informazioni della caldaia e dei termostati:

- controllare la temperatura della stanza e gli stati del termostato;
- consultare temperature di riscaldamento e acqua calda sanitaria, attività e
  stato di errore della caldaia;
- regolare, dopo averli abilitati, i setpoint del termostato e della caldaia;
- consultare e modificare la programmazione settimanale con un pannello e una
  scheda dedicati.

Le letture sono informative: le funzioni disponibili dipendono dai dati forniti
dal tuo impianto e dal servizio cloud. Non sono disponibili comandi per
accendere o spegnere il relè della caldaia.

## Installazione

È necessario Home Assistant e un account Ferroli Connect con almeno un
dispositivo visibile nell'app. Home Assistant deve poter raggiungere i servizi
Ferroli Connect. La versione testata è Home Assistant Core 2026.10.x; al
momento non è dichiarata una versione minima.

### 1. Installa dal Marketplace

1. Apri **Marketplace** in Home Assistant.
2. Cerca **Ferroli Connect**.
3. Apri la scheda dell'integrazione e seleziona **Installa**.
4. Segui le istruzioni per completare l'installazione o riavviare Home Assistant.

Se non trovi l'integrazione, aggiungi il repository
`https://github.com/netcraker01/ha-ferroli-connect` da
**HACS → Aggiungi dal collegamento**. 
Scarica quindi Ferroli Connect e, se necessario, riavvia Home Assistant.

### 2. Installa con HACS (2026.11 e precedenti)

Se Ferroli Connect non è disponibile nel Marketplace, puoi usare HACS:

1. Apri **HACS → Integrazioni → Esplora e scarica**.
2. Cerca **Ferroli Connect**, apri la scheda e seleziona **Scarica**.
3. Riavvia Home Assistant.

Se non trovi l'integrazione, aggiungi il repository
`https://github.com/netcraker01/ha-ferroli-connect` da
**HACS → ⋮ → Repository personalizzati**, scegliendo la categoria
**Integrazione**. Scarica quindi Ferroli Connect e riavvia Home Assistant.

### 3. Installazione manuale

1. Scarica l'ultima versione dalla pagina
   [GitHub Releases](https://github.com/netcraker01/ha-ferroli-connect/releases/latest).
2. Nella cartella di configurazione di Home Assistant (quella che contiene
   `configuration.yaml`), crea `custom_components` se non esiste.
3. Copia la cartella `custom_components/ferroli_connect` dai file scaricati
   dentro quella directory. Il percorso finale deve essere
   `custom_components/ferroli_connect/manifest.json`.
4. Riavvia Home Assistant.

Per aggiornare un'installazione manuale, sostituisci la cartella
dell'integrazione con quella della nuova versione e riavvia Home Assistant.

## Configurazione

1. Vai in **Impostazioni → Dispositivi e servizi → Aggiungi integrazione**.
2. Cerca **Ferroli Connect** e inserisci username e password dell'account.
3. Scegli il dispositivo da aggiungere.
4. Se vuoi, seleziona il modello della caldaia per le informazioni sui codici
   di errore.

La password viene usata per accedere e non viene conservata. Home Assistant
memorizza il nome utente e un token di accesso per mantenere la connessione:
proteggi la configurazione di Home Assistant e i relativi backup.

Se il token scade, Home Assistant ti chiederà di accedere di nuovo. Inserisci
le credenziali Ferroli Connect e l'integrazione si aggiornerà.

## Funzionalità

### Monitoraggio

Senza attivare i controlli, Home Assistant può mostrare temperatura e stato
del termostato, temperature dell'acqua di riscaldamento e dell'acqua calda
sanitaria, attività di riscaldamento e bruciatore, pressione dell'acqua,
modulazione e modalità Estate/Inverno se comunicata dal dispositivo. Alcune
letture ed entità diagnostiche dipendono dai dati forniti dal modello.

### Cataloghi dei codici errore

Sono disponibili cataloghi opzionali per questi modelli:

- [BLUEHELIX HITECH RRT C](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.pdf)
- [BLUEHELIX ALPHA C](custom_components/ferroli_connect/error_codes/bluehelix_alpha_c.pdf)
- [BLUEHELIX HITECH RRT K 50](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_k_50.pdf)
- [BLUEHELIX THETA 24 C](custom_components/ferroli_connect/error_codes/bluehelix_theta_24_c.pdf)

Le descrizioni sono indicative, non costituiscono una diagnosi. Consulta
sempre il manuale ufficiale della caldaia e un tecnico qualificato. Confermare
una riparazione in Home Assistant chiude solo la notifica: non invia comandi
alla caldaia e non verifica che il guasto sia stato risolto.

<details>
<summary>Contribuisci a un catalogo di codici errore</summary>

Hai un modello di caldaia non presente nell'elenco? Aiutaci ad ampliare i
cataloghi contribuendo un file JSON che segua la struttura di un
[catalogo esistente](custom_components/ferroli_connect/error_codes/bluehelix_hitech_rrt_c.json),
con le sezioni localizzate `definitions`, `extras` e `codes`. Apri una pull
request con il catalogo e registra il modello in
[`const.py`](custom_components/ferroli_connect/const.py); se ti serve una mano,
apri una [issue](https://github.com/netcraker01/ha-ferroli-connect/issues).
</details>

## I controlli richiedono la tua autorizzazione esplicita

L'aggiunta dell'integrazione abilita solo le letture. **Nessun controllo viene
autorizzato automaticamente.** Durante la configurazione del dispositivo,
seleziona esplicitamente ogni opzione desiderata oppure attivala in seguito
da **Impostazioni → Dispositivi e servizi → Ferroli Connect → Configura**.
Le tre autorizzazioni sono indipendenti:

- **«Ho capito, abilita il controllo tramite termostato»** — aggiunge i
  controlli di temperatura e modalità del termostato stanza. Home Assistant
  attende una lettura aggiornata che corrisponda al comando.
- **«Ho capito, abilita il controllo dei setpoint della caldaia»** — aggiunge
  i controlli target per l'acqua di riscaldamento e l'acqua calda sanitaria.
  Home Assistant attende una telemetria corrispondente.
- **«Ho capito, abilita invio programmazione e temperature T1 / T2 / T3»** —
  aggiunge temperature programma, editor e invio degli orari. L'esito indica
  **inviato**, ma non conferma il salvataggio o l'applicazione sul termostato.

Se un'opzione resta deselezionata, i relativi controlli non vengono creati.
Puoi modificare le scelte da **Configura**; Home Assistant ricaricherà
l'integrazione dopo il salvataggio.

Il controllo del termostato supporta le modalità **Heat/Off** e le modalità
**Manuale**, **Vacanza** e **Programmazione**. Per alcune modifiche il
termostato deve prima comunicare uno stato e un target manuale validi.

I setpoint della caldaia accettano questi intervalli:

- acqua di riscaldamento: **25–85 °C**, a passi di 1 °C;
- acqua calda sanitaria: **30–65 °C**, a passi di 1 °C.

La temperatura target del termostato stanza supporta **5–35 °C**, a passi di
0,5 °C. Le temperature T1/T2/T3 della programmazione supportano **5–35 °C**,
a passi di 0,5 °C.

## Programma settimanale

Abilita **«Ho capito, abilita invio programmazione e temperature T1 / T2 /
T3»** nelle opzioni dell'integrazione. Puoi aprire il pannello
**Connect Programmazione** dalla barra laterale oppure aggiungere la scheda
al dashboard. La scheda include un **editor visuale** con titolo opzionale e
selettore dell'entità sensore del programma. È possibile configurarla anche
in YAML:

```yaml
type: custom:ferroli-weekly-schedule
title: Programma riscaldamento # facoltativo
entity: sensor.thermostat_program_temperature # facoltativo; selezionabile dall'editor visuale
# device_id: "0123ABCD" # compatibilità con vecchie schede; per le nuove usa entity
```

`type` è obbligatorio. `title` cambia il titolo della scheda. `entity`
seleziona il sensore della temperatura programmata del termostato; se
impostato, il selettore del termostato interno alla scheda viene nascosto.
Entrambi i campi facoltativi sono disponibili nell'editor visuale. Le schede
esistenti possono mantenere il campo legacy `device_id`.

La scheda permette di scegliere un termostato e un giorno, aggiornare le
letture e modificare gli intervalli di mezz'ora. Le tre fasce sono:

- **T1 – Antigelo**
- **T2 – Economica**
- **T3 – Comfort**

Il programma letto viene mostrato solo per i giorni effettivamente restituiti
dal termostato. Per inviare l'intera settimana devono essere disponibili tutti
i sette giorni. Se non è ancora disponibile una programmazione da mostrare, la
bozza iniziale usa T2 per tutte le fasce: **non viene inviata finché non
selezioni esplicitamente l'invio**.

Il polling periodico legge dal termostato i programmi e le temperature
T1/T2/T3. La conferma che un invio è stato effettuato non prova, da sola, che
il termostato abbia salvato o applicato la modifica. Quando è disponibile, il
valore inviato viene mostrato come **inviato / non confermato**; l'indicazione
è temporanea e viene persa se l'integrazione viene ricaricata. Il polling
continua a fornire i valori letti dal dispositivo.

## Privacy e limiti

- L'integrazione comunica con i servizi cloud Ferroli Connect; non richiede la
  configurazione di un broker MQTT locale.
- Questa integrazione si collega agli stessi server dell'app Ferroli Connect.
  Come l'app, anche la sua funzionalità dipende direttamente dalla connessione
  Internet verso questi servizi. Se hai le competenze tecniche e l'hardware
  per eseguire un reindirizzamento DNS, puoi usare questa alternativa locale:

  [![Repository GitHub dell'Alternativa Locale](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)
  [![Link diretto dell'Alternativa Locale nel Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- La password non viene memorizzata. Il token di accesso sì: proteggi i file e
  i backup di Home Assistant.
- Il progetto è comunitario e non tutte le combinazioni di caldaia,
  termostato e firmware sono state verificate.
- La programmazione e le temperature T1/T2/T3 sono funzioni di invio, non
  scritture confermate.
- Non sono disponibili il controllo del relè della caldaia e una funzione di
  consultazione dello storico degli allarmi.
- L'interfaccia di Home Assistant è tradotta in inglese, spagnolo, italiano,
  greco, polacco e rumeno.

Per i dettagli sul comportamento, i servizi Home Assistant, i limiti tecnici e
i test, consulta la [documentazione tecnica](docs/TECHNICAL.md).

## Risoluzione dei problemi

- **Credenziali non valide:** verifica username e password nell'app Ferroli
  Connect e riprova. Se la connessione era già configurata, completa la
  richiesta di nuova autenticazione di Home Assistant.
- **Nessun dispositivo trovato:** controlla che l'account Ferroli Connect
  abbia almeno un dispositivo registrato e visibile.
- **Entità non disponibili:** verifica la connessione di Home Assistant a
  Internet e che il dispositivo sia raggiungibile tramite Ferroli Connect.
  La disponibilità delle singole entità può variare in base ai dati del
  dispositivo.
- **Un comando non viene accettato:** controlla che la relativa opzione sia
  attiva. Per il termostato possono essere necessari uno stato noto e un
  target manuale salvato.
- **Programmazione incompleta:** aggiorna le letture del termostato. I giorni
  che non vengono restituiti non sono riempiti automaticamente; per inviare
  tutta la settimana devono essere presenti tutti e sette.

Per segnalare un problema, apri una
[segnalazione GitHub](https://github.com/netcraker01/ha-ferroli-connect/issues)
indicando il modello della caldaia, la versione di Home Assistant e quella
dell'integrazione. Rimuovi sempre password, token e credenziali dai log prima
di condividerli.

## Licenza e marchi

Distribuito con licenza [MIT](LICENSE). Ferroli e gli altri marchi citati
appartengono ai rispettivi proprietari.

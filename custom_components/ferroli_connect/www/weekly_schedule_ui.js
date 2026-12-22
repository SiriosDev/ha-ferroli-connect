const DOMAIN = "ferroli_connect";
const SEND_SERVICE = "set_schedule";
const DOCUMENTATION_URL =
  "https://github.com/SiriosDev/ha-ferroli-connect#card-and-panel";
const DAYS = [
  "sunday",
  "monday",
  "tuesday",
  "wednesday",
  "thursday",
  "friday",
  "saturday",
];
const DEFAULT_RGB_COLORS = {
  t1_color: [52, 152, 219],
  t2_color: [241, 196, 15],
  t3_color: [231, 76, 60],
  active_slot_color: [46, 125, 50],
};
const COLOR_VARIABLES = {
  t1_color: "--ferroli-t1-color",
  t2_color: "--ferroli-t2-color",
  t3_color: "--ferroli-t3-color",
  active_slot_color: "--ferroli-active-slot-color",
};
const UI_TEXT = {
  en: {
    title: "Schedule",
    customTitle: "Custom title",
    customTitleDescription: "Leave blank to use the default card title.",
    showTitle: "Show card title",
    showTitleDescription: "Turn this off to hide the title above the schedule.",
    documentation: "Open documentation",
    showTemperatures: "Show T1/T2/T3 temperature controls",
    showTemperaturesDescription:
      "Turn this off to hide the temperature controls.",
    showActiveSlot: "Highlight the active time",
    showActiveSlotDescription:
      "Turn this off to disable highlighting of the current half-hour period.",
    t1Color: "T1 color",
    t2Color: "T2 color",
    t3Color: "T3 color",
    activeSlotColor: "Active time highlight color",
    colorDescription: "Choose a color for this schedule band.",
    activeSlotColorDescription: "Choose the border color for the active time.",
    thermostat: "Thermostat",
    programSensor: "Scheduled temperature sensor",
    programSensorDescription:
      "Choose the Ferroli scheduled-temperature sensor to use for this card.",
    day: "Day",
    send: "Send schedule",
    read: "Refresh sensor",
    refreshed: "Refresh complete.",
    cardEntityDescription:
      "Choose the Ferroli scheduled-temperature sensor this card should use. Selecting it hides the in-card thermostat selector.",
    noTargets: "No thermostat with schedule sending enabled was found.",
    reading: "Refreshing thermostat sensor…",
    refreshFailed: "Sensor refresh failed",
    partialRead: "Schedule incomplete. All seven days are required to send.",
    noDayData: "No schedule is available for this day.",
    sent: "Sent",
    sendFailed: "Send failed",
    band: "Band",
    bands: ["T1 / Frost", "T2 / Economy", "T3 / Comfort"],
    sunday: "Sunday",
    monday: "Monday",
    tuesday: "Tuesday",
    wednesday: "Wednesday",
    thursday: "Thursday",
    friday: "Friday",
    saturday: "Saturday",
  },
  es: {
    title: "Programación",
    customTitle: "Título personalizado",
    customTitleDescription:
      "Déjalo en blanco para usar el título predeterminado de la tarjeta.",
    showTitle: "Mostrar título de la tarjeta",
    showTitleDescription:
      "Desactívalo para ocultar el título de la programación.",
    documentation: "Abrir documentación",
    showTemperatures: "Mostrar controles de temperatura T1/T2/T3",
    showTemperaturesDescription:
      "Desactívalo para ocultar los controles de temperatura.",
    showActiveSlot: "Resaltar la hora activa",
    showActiveSlotDescription:
      "Desactívalo para ocultar el resaltado del periodo actual de media hora.",
    t1Color: "Color de T1",
    t2Color: "Color de T2",
    t3Color: "Color de T3",
    activeSlotColor: "Color del resaltado de la hora activa",
    colorDescription: "Elige un color para este nivel de temperatura.",
    activeSlotColorDescription: "Elige el color del borde de la hora activa.",
    thermostat: "Termostato",
    programSensor: "Sensor de temperatura programada",
    programSensorDescription:
      "Elige el sensor Ferroli de temperatura programada que usará esta tarjeta.",
    day: "Día",
    send: "Confirmar programación",
    read: "Actualizar sensor",
    refreshed: "Actualización completada.",
    cardEntityDescription:
      "Elige el sensor Ferroli de temperatura programada que usará esta tarjeta. Al seleccionarlo, se oculta el selector interno.",
    noTargets:
      "No se encontró ningún termostato con el envío del programa activado.",
    reading: "Actualizando el sensor del termostato…",
    refreshFailed: "Error al actualizar el sensor",
    partialRead:
      "La programación está incompleta. Se necesitan los siete días para enviarla.",
    noDayData: "No hay programación disponible para este día.",
    sent: "Enviado",
    sendFailed: "Error de envío",
    band: "Nivel",
    bands: ["T1 / Antihielo", "T2 / Económica", "T3 / Confort"],
    sunday: "Domingo",
    monday: "Lunes",
    tuesday: "Martes",
    wednesday: "Miércoles",
    thursday: "Jueves",
    friday: "Viernes",
    saturday: "Sábado",
  },
  it: {
    title: "Programmazione",
    customTitle: "Titolo personalizzato",
    customTitleDescription:
      "Lascia vuoto per usare il titolo predefinito della scheda.",
    showTitle: "Mostra il titolo della scheda",
    showTitleDescription:
      "Disattiva per nascondere il titolo sopra la programmazione.",
    documentation: "Apri la documentazione",
    showTemperatures: "Mostra i controlli temperatura T1/T2/T3",
    showTemperaturesDescription:
      "Disattiva per nascondere i controlli della temperatura.",
    showActiveSlot: "Evidenzia l'ora attiva",
    showActiveSlotDescription:
      "Disattiva per rimuovere l'evidenziazione della mezz'ora corrente.",
    t1Color: "Colore T1",
    t2Color: "Colore T2",
    t3Color: "Colore T3",
    activeSlotColor: "Colore evidenziazione ora attiva",
    colorDescription: "Scegli un colore per questo livello di temperatura.",
    activeSlotColorDescription: "Scegli il colore del bordo dell'ora attiva.",
    thermostat: "Termostato",
    programSensor: "Sensore della temperatura programmata",
    programSensorDescription:
      "Scegli il sensore Ferroli della temperatura programmata da usare per questa scheda.",
    day: "Giorno",
    send: "Conferma programmazione",
    read: "Ricarica sensore",
    refreshed: "Ricarica completata.",
    cardEntityDescription:
      "Scegli il sensore Ferroli della temperatura programmata da usare. Selezionandolo, il selettore interno viene nascosto.",
    noTargets: "Nessun termostato con invio della programmazione abilitato.",
    reading: "Aggiornamento del sensore del termostato…",
    refreshFailed: "Aggiornamento del sensore non riuscito",
    partialRead:
      "La programmazione è incompleta. Per inviarla servono tutti e sette i giorni.",
    noDayData: "Nessuna programmazione disponibile per questo giorno.",
    sent: "Inviato",
    sendFailed: "Invio non riuscito",
    band: "Livello",
    bands: ["T1 / Antigelo", "T2 / Economica", "T3 / Comfort"],
    sunday: "Domenica",
    monday: "Lunedì",
    tuesday: "Martedì",
    wednesday: "Mercoledì",
    thursday: "Giovedì",
    friday: "Venerdì",
    saturday: "Sabato",
  },
  el: {
    title: "Πρόγραμμα",
    customTitle: "Προσαρμοσμένος τίτλος",
    customTitleDescription:
      "Αφήστε κενό για να χρησιμοποιηθεί ο προεπιλεγμένος τίτλος της κάρτας.",
    showTitle: "Εμφάνιση τίτλου κάρτας",
    showTitleDescription:
      "Απενεργοποιήστε το για να αποκρύψετε τον τίτλο πάνω από το πρόγραμμα.",
    documentation: "Άνοιγμα τεκμηρίωσης",
    showTemperatures: "Εμφάνιση ελέγχων θερμοκρασίας T1/T2/T3",
    showTemperaturesDescription:
      "Απενεργοποιήστε το για να αποκρύψετε τους ελέγχους θερμοκρασίας.",
    showActiveSlot: "Επισήμανση ενεργής ώρας",
    showActiveSlotDescription:
      "Απενεργοποιήστε το για να μην επισημαίνεται το τρέχον ημίωρο.",
    t1Color: "Χρώμα T1",
    t2Color: "Χρώμα T2",
    t3Color: "Χρώμα T3",
    activeSlotColor: "Χρώμα επισήμανσης ενεργής ώρας",
    colorDescription: "Επιλέξτε χρώμα για αυτό το επίπεδο θερμοκρασίας.",
    activeSlotColorDescription:
      "Επιλέξτε το χρώμα περιγράμματος της ενεργής ώρας.",
    thermostat: "Θερμοστάτης",
    programSensor: "Αισθητήρας προγραμματισμένης θερμοκρασίας",
    programSensorDescription:
      "Επιλέξτε τον αισθητήρα Ferroli προγραμματισμένης θερμοκρασίας για αυτήν την κάρτα.",
    day: "Ημέρα",
    send: "Επιβεβαίωση προγράμματος",
    read: "Ανανέωση αισθητήρα",
    refreshed: "Η ανανέωση ολοκληρώθηκε.",
    cardEntityDescription:
      "Επιλέξτε τον αισθητήρα Ferroli προγραμματισμένης θερμοκρασίας. Με την επιλογή, αποκρύπτεται ο εσωτερικός επιλογέας.",
    noTargets:
      "Δεν βρέθηκε θερμοστάτης με ενεργοποιημένη την αποστολή προγράμματος.",
    sent: "Στάλθηκε",
    sendFailed: "Αποτυχία αποστολής",
    band: "Επίπεδο",
    bands: ["T1 / Αντιπαγετική", "T2 / Οικονομική", "T3 / Άνεσης"],
    sunday: "Κυριακή",
    monday: "Δευτέρα",
    tuesday: "Τρίτη",
    wednesday: "Τετάρτη",
    thursday: "Πέμπτη",
    friday: "Παρασκευή",
    saturday: "Σάββατο",
  },
  pl: {
    title: "Program",
    customTitle: "Własny tytuł",
    customTitleDescription: "Pozostaw puste, aby użyć domyślnego tytułu karty.",
    showTitle: "Pokaż tytuł karty",
    showTitleDescription: "Wyłącz, aby ukryć tytuł nad programem.",
    documentation: "Otwórz dokumentację",
    showTemperatures: "Pokaż ustawienia temperatur T1/T2/T3",
    showTemperaturesDescription: "Wyłącz, aby ukryć ustawienia temperatury.",
    showActiveSlot: "Wyróżnij aktywną godzinę",
    showActiveSlotDescription:
      "Wyłącz, aby nie wyróżniać bieżącego półgodzinnego przedziału.",
    t1Color: "Kolor T1",
    t2Color: "Kolor T2",
    t3Color: "Kolor T3",
    activeSlotColor: "Kolor wyróżnienia aktywnej godziny",
    colorDescription: "Wybierz kolor dla tego poziomu temperatury.",
    activeSlotColorDescription: "Wybierz kolor obramowania aktywnej godziny.",
    thermostat: "Termostat",
    programSensor: "Czujnik zaprogramowanej temperatury",
    programSensorDescription:
      "Wybierz czujnik Ferroli zaprogramowanej temperatury dla tej karty.",
    day: "Dzień",
    send: "Zatwierdź program",
    read: "Odśwież czujnik",
    refreshed: "Odświeżanie zakończone.",
    cardEntityDescription:
      "Wybierz czujnik Ferroli zaprogramowanej temperatury używany przez tę kartę. Po wyborze selektor termostatu zostanie ukryty.",
    noTargets: "Nie znaleziono termostatu z włączoną wysyłką programu.",
    sent: "Wysłano",
    sendFailed: "Wysyłanie nie powiodło się",
    band: "Poziom",
    bands: ["T1 / Przeciwmrozowa", "T2 / Ekonomiczna", "T3 / Komfortowa"],
    sunday: "Niedziela",
    monday: "Poniedziałek",
    tuesday: "Wtorek",
    wednesday: "Środa",
    thursday: "Czwartek",
    friday: "Piątek",
    saturday: "Sobota",
  },
  ro: {
    title: "Program",
    customTitle: "Titlu personalizat",
    customTitleDescription:
      "Lăsați necompletat pentru a folosi titlul implicit al cardului.",
    showTitle: "Afișați titlul cardului",
    showTitleDescription:
      "Dezactivați pentru a ascunde titlul de deasupra programului.",
    documentation: "Deschideți documentația",
    showTemperatures: "Afișați comenzile de temperatură T1/T2/T3",
    showTemperaturesDescription:
      "Dezactivați pentru a ascunde comenzile de temperatură.",
    showActiveSlot: "Evidențiați ora activă",
    showActiveSlotDescription:
      "Dezactivați pentru a elimina evidențierea intervalului curent de jumătate de oră.",
    t1Color: "Culoare T1",
    t2Color: "Culoare T2",
    t3Color: "Culoare T3",
    activeSlotColor: "Culoarea evidențierii orei active",
    colorDescription: "Alegeți o culoare pentru acest nivel de temperatură.",
    activeSlotColorDescription: "Alegeți culoarea conturului orei active.",
    thermostat: "Termostat",
    programSensor: "Senzor de temperatură programată",
    programSensorDescription:
      "Alegeți senzorul Ferroli de temperatură programată pentru acest card.",
    day: "Zi",
    send: "Confirmați programul",
    read: "Reîmprospătați senzorul",
    refreshed: "Reîmprospătarea s-a încheiat.",
    cardEntityDescription:
      "Alegeți senzorul Ferroli de temperatură programată folosit de acest card. După selectare, selectorul termostatului este ascuns.",
    noTargets:
      "Nu a fost găsit niciun termostat cu trimiterea programului activată.",
    sent: "Trimis",
    sendFailed: "Trimiterea a eșuat",
    band: "Nivel",
    bands: ["T1 / Antiîngheț", "T2 / Economică", "T3 / Confort"],
    sunday: "Duminică",
    monday: "Luni",
    tuesday: "Marți",
    wednesday: "Miercuri",
    thursday: "Joi",
    friday: "Vineri",
    saturday: "Sâmbătă",
  },
  fr: {
    title: "Programme",
    customTitle: "Titre personnalisé",
    customTitleDescription:
      "Laissez vide pour utiliser le titre par défaut de la carte.",
    showTitle: "Afficher le titre de la carte",
    showTitleDescription:
      "Désactivez pour cacher le titre au-dessus du programme.",
    documentation: "Ouvrir la documentation",
    showTemperatures: "Afficher les commandes de température T1/T2/T3",
    showTemperaturesDescription:
      "Désactivez pour cacher les commandes de température.",
    showActiveSlot: "Mettre en évidence l'heure active",
    showActiveSlotDescription:
      "Désactivez pour masquer la mise en évidence de la période actuelle de trente minutes.",
    t1Color: "Couleur T1",
    t2Color: "Couleur T2",
    t3Color: "Couleur T3",
    activeSlotColor: "Couleur de mise en évidence de l'heure active",
    colorDescription: "Choisissez une couleur pour ce niveau de température.",
    activeSlotColorDescription:
      "Choisissez la couleur de la bordure de l'heure active.",
    thermostat: "Thermostats",
    programSensor: "Capteur de température programmée",
    programSensorDescription:
      "Sélectionnez le capteur Ferroli de température programmée pour cette carte.",
    day: "Jour",
    send: "Confirmer le programme",
    read: "Rafraîchir le capteur",
    refreshed: "Rafraîchissement terminé.",
    cardEntityDescription:
      "Sélectionnez le capteur Ferroli de température programmée utilisé par cette carte. Après sélection, le sélecteur du thermostats est masqué.",
    noTargets:
      "Aucun thermostats avec l'envoi du programme activé n'a été trouvé.",
    sent: "Envoyé",
    sendFailed: "L'envoi a échoué",
    band: "Niveau",
    bands: ["T1 / Anti-gel", "T2 / Économique", "T3 / Confort"],
    sunday: "Dimanche",
    monday: "Lundi",
    tuesday: "Mardi",
    wednesday: "Mercredi",
    thursday: "Jeudi",
    friday: "Vendredi",
    saturday: "Samedi",
  },
};

function defaultProgram() {
  return DAYS.map(() => Array(48).fill(2));
}

function isValidRgbColor(color) {
  return (
    Array.isArray(color) &&
    color.length === 3 &&
    color.every(
      (channel) => Number.isInteger(channel) && channel >= 0 && channel <= 255,
    )
  );
}

function bandAtPosition(position) {
  const boundedPosition = Math.min(1, Math.max(0, position));
  return Math.max(1, 3 - Math.floor(boundedPosition * 3));
}

function isTapGesture(startX, startY, endX, endY) {
  return Math.hypot(endX - startX, endY - startY) < 8;
}

function todayIndex(date = new Date()) {
  return date.getDay();
}

function millisecondsUntilNextHalfHour(date = new Date()) {
  const minutesUntilBoundary = 30 - (date.getMinutes() % 30);
  return (
    minutesUntilBoundary * 60_000 -
    date.getSeconds() * 1_000 -
    date.getMilliseconds() +
    1_000
  );
}

function isActiveScheduleSlot(attributes, day, timeRange) {
  return (
    attributes?.active_day === day &&
    attributes?.active_time_range === timeRange
  );
}

function selectTargetDevice(
  targets,
  selectedDeviceId,
  preferredEntityId,
  preferredDeviceId,
) {
  const preferredEntity = targets.find(
    (target) => target.entityId === preferredEntityId,
  );
  if (preferredEntity) {
    return preferredEntity.deviceId;
  }
  if (
    preferredDeviceId &&
    targets.some((target) => target.deviceId === preferredDeviceId)
  ) {
    return preferredDeviceId;
  }
  return targets.some((target) => target.deviceId === selectedDeviceId)
    ? selectedDeviceId
    : targets[0]?.deviceId || "";
}

function selectProgramTemperatureEntity(states, deviceId, band) {
  if (!deviceId || !Number.isInteger(band) || band < 1 || band > 3) {
    return "";
  }
  return (
    Object.entries(states || {}).find(
      ([entityId, state]) =>
        entityId.startsWith("number.") &&
        state.attributes?.thermostat_device_id === deviceId &&
        state.attributes?.program_temperature_band === band,
    )?.[0] || ""
  );
}

function localize(hass) {
  const language = (hass?.locale?.language || "en").split("-")[0].toLowerCase();
  return { ...UI_TEXT.en, ...(UI_TEXT[language] || {}) };
}

function isValidDayProgram(slots) {
  return (
    Array.isArray(slots) &&
    slots.length === 48 &&
    slots.every((slot) => Number.isInteger(slot) && slot >= 1 && slot <= 3)
  );
}

function isCompleteProgram(program) {
  const days = Array.isArray(program)
    ? program
    : program && typeof program === "object"
      ? DAYS.map((day) => program[day])
      : null;
  return (
    Array.isArray(days) &&
    days.length === 7 &&
    days.every(
      (slots) =>
        Array.isArray(slots) &&
        slots.length === 48 &&
        slots.every((slot) => Number.isInteger(slot) && slot >= 1 && slot <= 3),
    )
  );
}

function toServiceProgram(program) {
  if (!isCompleteProgram(program)) {
    throw new Error("A complete 7×48 schedule is required");
  }
  const days = Array.isArray(program)
    ? program
    : DAYS.map((day) => program[day]);
  return Object.fromEntries(DAYS.map((day, index) => [day, [...days[index]]]));
}

class FerroliWeeklyScheduleEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._drafts = new Map();
    this._dirty = new Set();
    this._selectedDevice = "";
    this._selectedDay = todayIndex();
    this._busy = false;
    this._readbackDays = new Map();
    this._partialReadback = new Set();
    this._readbackPending = new Set();
    this._dragPointerId = null;
    this._dragSlots = [];
    this._slotSetters = [];
    this._notice = "";
    this._noticeError = false;
    this._noticeSuccess = false;
  }

  connectedCallback() {
    this._scheduleActiveSlotRefresh();
  }

  disconnectedCallback() {
    clearTimeout(this._activeSlotRefreshTimer);
    this._activeSlotRefreshTimer = null;
  }

  _scheduleActiveSlotRefresh() {
    clearTimeout(this._activeSlotRefreshTimer);
    this._activeSlotRefreshTimer = setTimeout(() => {
      this._renderProgram();
      this._scheduleActiveSlotRefresh();
    }, millisecondsUntilNextHalfHour());
  }

  set hass(hass) {
    this._hass = hass;
    this._ensureMarkup();
    this._updateTargets();
  }

  set preferredEntityId(entityId) {
    this._preferredEntityId = entityId || "";
    if (this._hass) {
      this._updateTargets();
    }
  }

  set legacyPreferredDeviceId(deviceId) {
    this._legacyPreferredDeviceId = deviceId || "";
    if (this._hass) {
      this._updateTargets();
    }
  }

  set title(title) {
    this._title = typeof title === "string" ? title.trim() : "";
    if (this._hass) {
      this._updateTargets();
    }
  }

  set cardMode(cardMode) {
    this.toggleAttribute("card-mode", Boolean(cardMode));
  }

  set panelMode(panelMode) {
    this.toggleAttribute("panel-mode", Boolean(panelMode));
  }

  set showTemperatures(showTemperatures) {
    this.toggleAttribute("hide-temperatures", !Boolean(showTemperatures));
  }

  set showTitle(showTitle) {
    this.toggleAttribute("hide-title", !Boolean(showTitle));
  }

  set showActiveSlot(showActiveSlot) {
    this.toggleAttribute("hide-active-slot", !Boolean(showActiveSlot));
  }

  set scheduleColors(colors) {
    for (const [key, variable] of Object.entries(COLOR_VARIABLES)) {
      const color = colors?.[key];
      if (isValidRgbColor(color)) {
        this.style.setProperty(variable, `rgb(${color.join(", ")})`);
      } else {
        this.style.removeProperty(variable);
      }
    }
  }

  set narrow(narrow) {
    this.toggleAttribute("narrow", Boolean(narrow));
  }

  _ensureMarkup() {
    if (this._sensorForm) {
      return;
    }
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; color: var(--primary-text-color); }
        .content { padding: 16px; container-type: inline-size; }
        :host([narrow]) .content { padding: 12px; }
        .heading { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 8px; }
        .title { min-width: 0; margin: 0; }
        :host([hide-title]) .title { display: none; }
        :host([panel-mode]) .heading { display: none; }
        .read { margin-left: auto; }
        .icon-button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
        .controls {
          display: grid;
          grid-template-columns: minmax(0, 1fr);
          grid-template-areas: "sensor" "schedule-controls";
          align-items: end;
          gap: 8px;
        }
        ha-form.sensor-form { grid-area: sensor; min-width: 0; }
        .schedule-controls {
          grid-area: schedule-controls;
          display: grid;
          grid-template-columns: minmax(0, 1fr) minmax(150px, 220px);
          align-items: stretch;
          column-gap: 12px;
        }
        .temperature-controls { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; min-width: 0; }
        ha-form.temperature-form, ha-form.day-form { min-width: 0; width: 100%; }
        ha-form[hidden] { display: none; }
        :host([hide-temperatures]) .schedule-controls { grid-template-columns: minmax(0, 1fr); }
        :host([hide-temperatures]) .temperature-controls { display: none; }
        @container (max-width: 640px) {
          .schedule-controls { grid-template-columns: minmax(0, 1fr); }
        }
        button { font: inherit; color: inherit; cursor: pointer; }
        button:disabled { cursor: not-allowed; opacity: .55; }
        .secondary { min-height: 40px; padding: 8px 14px; border: 1px solid var(--divider-color); border-radius: 6px; background: var(--card-background-color); }
        .actions { display: flex; align-items: center; justify-content: flex-end; margin-left: auto; }
        .icon-button { display: grid; width: 40px; height: 40px; padding: 8px; place-items: center; }
        .icon-button ha-icon { --mdc-icon-size: 20px; }
        .footer { display: flex; align-items: center; gap: 16px; margin-top: 12px; }
        ha-button.send { flex: 0 0 auto; }
        .notice { box-sizing: border-box; flex: 1 1 auto; min-width: 0; height: 3.4em; margin: 0; overflow-y: auto; line-height: 1.4; }
        .notice.error { color: var(--error-color); }
        .notice.success { color: var(--success-color, var(--primary-color)); }
        .chart-layout { display: grid; grid-template-columns: 44px minmax(0, 1fr); margin-top: 10px; }
        .chart { min-width: 0; overflow-x: auto; }
        .chart-content { min-width: 1000px; }
        .levels { position: relative; z-index: 2; display: grid; grid-template-rows: repeat(3, 1fr); height: 126px; background: var(--card-background-color); }
        .level { display: flex; align-items: center; padding-left: 7px; font-size: 12px; font-weight: 600; }
        .level-t3 { background: color-mix(in srgb, var(--ferroli-t3-color, var(--error-color, #e74c3c)) 28%, transparent); }
        .level-t2 { background: color-mix(in srgb, var(--ferroli-t2-color, var(--warning-color, #f1c40f)) 28%, transparent); }
        .level-t1 { background: color-mix(in srgb, var(--ferroli-t1-color, var(--info-color, #3498db)) 28%, transparent); }
        .grid, .time-axis { display: grid; grid-template-columns: repeat(48, minmax(12px, 1fr)); gap: 3px; }
        .slot { box-sizing: border-box; position: relative; height: 126px; border: 1px solid var(--divider-color); border-radius: 4px; background: linear-gradient(to top, color-mix(in srgb, var(--ferroli-t1-color, var(--info-color, #3498db)) 28%, transparent) 0 33.33%, color-mix(in srgb, var(--ferroli-t2-color, var(--warning-color, #f1c40f)) 28%, transparent) 33.33% 66.66%, color-mix(in srgb, var(--ferroli-t3-color, var(--error-color, #e74c3c)) 28%, transparent) 66.66% 100%); cursor: ns-resize; touch-action: pan-x pan-y; }
        .slot.active-slot { border: 2px solid var(--ferroli-active-slot-color, var(--success-color, #2e7d32)); }
        :host([hide-active-slot]) .slot.active-slot { border: 1px solid var(--divider-color); }
        .slot::before { content: ""; position: absolute; bottom: 0; left: 25%; width: 50%; height: var(--fill-height); border-radius: 3px 3px 0 0; background: var(--band-color); opacity: .8; pointer-events: none; }
        .slot:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; z-index: 1; }
        .time-axis { height: 20px; margin-top: 5px; font-size: 10px; }
        .time-axis span { white-space: nowrap; }
      </style>
      <div class="content">
        <div class="heading">
          <h2 class="title"></h2>
          <button class="secondary icon-button read" type="button">
            <ha-icon icon="mdi:refresh"></ha-icon>
          </button>
        </div>
        <div class="controls">
          <ha-form class="sensor-form"></ha-form>
          <div class="schedule-controls">
            <div class="temperature-controls">
              <ha-form class="temperature-form"></ha-form>
              <ha-form class="temperature-form"></ha-form>
              <ha-form class="temperature-form"></ha-form>
            </div>
            <ha-form class="day-form"></ha-form>
          </div>
        </div>
        <div class="chart-layout">
          <div class="levels" aria-hidden="true">
            <span class="level level-t3">T3</span>
            <span class="level level-t2">T2</span>
            <span class="level level-t1">T1</span>
          </div>
          <div class="chart">
            <div class="chart-content">
              <div class="grid" role="group"></div>
              <div class="time-axis" aria-hidden="true"></div>
            </div>
          </div>
        </div>
        <div class="footer">
          <p class="notice" role="status"></p>
          <div class="actions">
            <ha-button class="send" appearance="accent"></ha-button>
          </div>
        </div>
      </div>
    `;
    this._sensorForm = this.shadowRoot.querySelector(".sensor-form");
    this._dayForm = this.shadowRoot.querySelector(".day-form");
    this._temperatureForms = [
      ...this.shadowRoot.querySelectorAll(".temperature-form"),
    ];
    this._temperatureEntityIds = ["", "", ""];
    this._pendingTemperatureValues = [null, null, null];
    this._temperatureEditing = [false, false, false];
    this._temperatureEditEntityIds = ["", "", ""];
    this._temperatureControls = this.shadowRoot.querySelector(
      ".temperature-controls",
    );
    this._grid = this.shadowRoot.querySelector(".grid");
    this._grid.addEventListener("pointerdown", (event) => {
      const slot = event.target.closest?.(".slot");
      if (!slot) {
        return;
      }
      if (event.pointerType === "touch") {
        this._touchGesture = {
          pointerId: event.pointerId,
          slot,
          clientX: event.clientX,
          clientY: event.clientY,
        };
        return;
      }
      event.preventDefault();
      this._dragPointerId = event.pointerId;
      this._dragSlots = Array.from(this._grid.children, (element) => ({
        element,
        bounds: element.getBoundingClientRect(),
      }));
      this._grid.setPointerCapture(event.pointerId);
      this._setBandFromPointer(slot, event.clientY);
    });
    this._grid.addEventListener("pointermove", (event) => {
      if (event.pointerId !== this._dragPointerId) {
        return;
      }
      const target = this._dragSlots.find(
        ({ bounds }) =>
          event.clientX >= bounds.left &&
          event.clientX <= bounds.right &&
          event.clientY >= bounds.top &&
          event.clientY <= bounds.bottom,
      );
      if (target) {
        this._setBandFromPointer(target.element, event.clientY);
      }
    });
    const stopDragging = (event) => {
      if (this._touchGesture?.pointerId === event.pointerId) {
        const gesture = this._touchGesture;
        this._touchGesture = null;
        if (
          event.type === "pointerup" &&
          isTapGesture(
            gesture.clientX,
            gesture.clientY,
            event.clientX,
            event.clientY,
          )
        ) {
          this._setBandFromPointer(gesture.slot, gesture.clientY);
        }
      }
      if (event.pointerId === this._dragPointerId) {
        this._dragPointerId = null;
        this._dragSlots = [];
      }
    };
    this._grid.addEventListener("pointerup", stopDragging);
    this._grid.addEventListener("pointercancel", stopDragging);
    this._sendButton = this.shadowRoot.querySelector(".send");
    this._readButton = this.shadowRoot.querySelector(".read");
    this._noticeElement = this.shadowRoot.querySelector(".notice");
    this._sensorForm.addEventListener("value-changed", (event) => {
      const { entity } = event.detail.value;
      const target = this._targets().find((item) => item.entityId === entity);
      if (!entity) {
        this._selectedDevice = "";
        this._notice = "";
        this._noticeError = false;
        this._noticeSuccess = false;
        this._renderProgram();
        return;
      }
      if (!target) {
        return;
      }
      const targetChanged = target && target.deviceId !== this._selectedDevice;
      if (targetChanged) {
        this._selectedDevice = target.deviceId;
        this._selectedDay = todayIndex();
        this._notice = "";
        this._noticeError = false;
        this._noticeSuccess = false;
        this._loadDraft();
        this._dayForm.data = { day: String(this._selectedDay) };
      }
      this._renderProgram();
    });
    this._dayForm.addEventListener("value-changed", (event) => {
      const selectedDay = Number(event.detail.value.day);
      if (
        Number.isInteger(selectedDay) &&
        selectedDay >= 0 &&
        selectedDay < 7 &&
        selectedDay !== this._selectedDay
      ) {
        this._selectedDay = selectedDay;
        this._notice = "";
        this._noticeError = false;
        this._noticeSuccess = false;
        this._renderProgram();
      }
    });
    this._temperatureForms.forEach((form, band) => {
      form.addEventListener("value-changed", (event) =>
        this._handleTemperatureEdit(band, event),
      );
      form.addEventListener("focusout", (event) =>
        this._handleTemperatureEdit(band, event),
      );
      form.addEventListener("keydown", (event) =>
        this._handleTemperatureEdit(band, event),
      );
    });
    this._sendButton.addEventListener("click", () => this._send());
    this._readButton.addEventListener("click", () => this._refresh());
  }

  _handleTemperatureEdit(band, event) {
    if (event.type === "value-changed") {
      const rawValue = event.detail?.value?.temperature;
      const value =
        rawValue === "" || rawValue === null || rawValue === undefined
          ? NaN
          : Number(rawValue);
      this._pendingTemperatureValues[band] = Number.isFinite(value)
        ? value
        : null;
      this._temperatureEditing[band] = true;
      this._temperatureEditEntityIds[band] = this._temperatureEntityIds[band];
      return;
    }

    if (
      (event.type === "keydown" && event.key !== "Enter") ||
      (event.type !== "keydown" && event.type !== "focusout")
    ) {
      return;
    }

    const temperature = this._pendingTemperatureValues[band];
    const entityId = this._temperatureEditEntityIds[band];
    this._pendingTemperatureValues[band] = null;
    this._temperatureEditing[band] = false;
    this._temperatureEditEntityIds[band] = "";
    if (temperature !== null && entityId) {
      this._setProgramTemperature(entityId, temperature);
    } else {
      this._updateTemperatureControls();
    }
  }

  _targets() {
    if (!this._hass) {
      return [];
    }
    const targets = Object.entries(this._hass.states)
      .filter(([, state]) => state.attributes.thermostat_device_id)
      .map(([entityId, state]) => ({
        deviceId: state.attributes.thermostat_device_id,
        entityId,
        name: state.attributes.friendly_name || entityId,
        state,
      }));
    return [
      ...new Map(targets.map((target) => [target.deviceId, target])).values(),
    ].sort((left, right) => left.name.localeCompare(right.name));
  }

  _updateTargets() {
    const text = localize(this._hass);
    const targets = this._targets();
    const hasPreferredEntity = Boolean(this._preferredEntityId);
    const selected = selectTargetDevice(
      targets,
      this._selectedDevice,
      this._preferredEntityId,
      this._legacyPreferredDeviceId,
    );
    this._selectedDevice = selected;
    const showEntitySelector =
      !hasPreferredEntity && !this._legacyPreferredDeviceId;
    this.toggleAttribute("entity-configured", !showEntitySelector);

    this.shadowRoot.querySelector(".title").textContent =
      this._title || text.title;
    this._sendButton.textContent = text.send;
    this._readButton.setAttribute("aria-label", text.read);
    this._readButton.title = text.read;
    this._sensorForm.hass = this._hass;
    this._sensorForm.hidden = !showEntitySelector;
    this._sensorForm.schema = showEntitySelector
      ? [
          {
            name: "entity",
            label: "",
            required: false,
            selector: {
              entity: {
                include_entities: targets.map((target) => target.entityId),
                filter: [{ domain: "sensor", integration: DOMAIN }],
              },
            },
          },
        ]
      : [];
    this._sensorForm.computeLabel = (field) => field.label;
    this._sensorForm.data = {
      entity:
        targets.find((target) => target.deviceId === selected)?.entityId || "",
    };
    this._dayForm.hass = this._hass;
    this._dayForm.schema = [
      {
        name: "day",
        label: text.day,
        selector: {
          select: {
            options: DAYS.map((day, index) => ({
              label: text[day] || day,
              value: String(index),
            })),
          },
        },
      },
    ];
    this._dayForm.computeLabel = (field) => field.label;
    this._dayForm.data = { day: String(this._selectedDay) };
    this._updateTemperatureControls(text);
    this._sendButton.disabled = !selected || this._busy;
    this._readButton.disabled = !selected || this._busy;

    if (selected && !this._dirty.has(selected)) {
      this._loadDraft();
    }
    if (!targets.length) {
      this._notice = text.noTargets;
    }
    this._renderProgram();
  }

  _updateTemperatureControls(text = localize(this._hass)) {
    const states = this._hass?.states || {};
    let availableControls = 0;
    this._temperatureForms.forEach((form, band) => {
      const entityId = selectProgramTemperatureEntity(
        states,
        this._selectedDevice,
        band + 1,
      );
      this._temperatureEntityIds[band] = entityId;
      if (
        this._temperatureEditing[band] &&
        this._temperatureEditEntityIds[band] !== entityId
      ) {
        this._pendingTemperatureValues[band] = null;
        this._temperatureEditing[band] = false;
        this._temperatureEditEntityIds[band] = "";
      }
      const state = entityId ? states[entityId] : null;
      const value = state ? Number(state.state) : NaN;
      form.hass = this._hass;
      form.schema = [
        {
          name: "temperature",
          label: text.bands[band],
          required: false,
          selector: {
            number: {
              min: 5,
              max: 35,
              step: 0.5,
              mode: "box",
              unit_of_measurement: "°C",
            },
          },
        },
      ];
      form.computeLabel = (field) => field.label;
      if (this._temperatureEditing[band]) {
        const pendingValue = this._pendingTemperatureValues[band];
        form.data = Number.isFinite(pendingValue)
          ? { temperature: pendingValue }
          : {};
      } else {
        form.data = Number.isFinite(value) ? { temperature: value } : {};
      }
      form.disabled = !entityId || this._busy;
      form.hidden = !entityId;
      if (entityId) {
        availableControls += 1;
      }
    });
    this._temperatureControls.hidden = availableControls !== 3;
  }

  _loadDraft() {
    if (!this._selectedDevice || this._dirty.has(this._selectedDevice)) {
      return;
    }
    const target = this._targets().find(
      (item) => item.deviceId === this._selectedDevice,
    );
    const state = target?.state;
    const candidate = state
      ? Object.fromEntries(DAYS.map((day) => [day, state.attributes[day]]))
      : null;
    const availableDays = new Set(
      DAYS.flatMap((day, index) =>
        isValidDayProgram(candidate?.[day]) ? [index] : [],
      ),
    );
    const isDeviceReadback =
      availableDays.size > 0 && state?.attributes.write_status !== "sent";
    if (availableDays.size) {
      const program = defaultProgram();
      for (const index of availableDays) {
        program[index] = [...candidate[DAYS[index]]];
      }
      this._drafts.set(this._selectedDevice, program);
      this._readbackDays.set(this._selectedDevice, availableDays);
      if (isDeviceReadback) {
        if (availableDays.size === DAYS.length) {
          this._partialReadback.delete(this._selectedDevice);
          if (this._notice === localize(this._hass).partialRead) {
            this._notice = "";
            this._noticeError = false;
            this._noticeSuccess = false;
          }
        } else {
          this._partialReadback.add(this._selectedDevice);
          this._notice = localize(this._hass).partialRead;
          this._noticeError = false;
          this._noticeSuccess = false;
        }
      } else {
        this._partialReadback.delete(this._selectedDevice);
      }
    } else {
      this._drafts.set(this._selectedDevice, defaultProgram());
      this._readbackDays.set(this._selectedDevice, new Set());
      this._partialReadback.delete(this._selectedDevice);
    }
  }

  _renderProgram() {
    if (!this._grid || !this._hass) {
      return;
    }
    const text = localize(this._hass);
    const program = this._drafts.get(this._selectedDevice);
    this._grid.replaceChildren();
    const readbackDays =
      this._readbackDays.get(this._selectedDevice) || new Set();
    const missingReadbackDay =
      this._partialReadback.has(this._selectedDevice) &&
      !readbackDays.has(this._selectedDay);
    this._grid.hidden =
      !program ||
      this._readbackPending.has(this._selectedDevice) ||
      missingReadbackDay;
    if (!program) {
      this._noticeElement.textContent = this._notice;
      this._noticeElement.classList.toggle("error", this._noticeError);
      this._noticeElement.classList.toggle("success", this._noticeSuccess);
      return;
    }
    if (this._readbackPending.has(this._selectedDevice)) {
      this._noticeElement.textContent = text.reading;
      this._noticeElement.classList.remove("error");
      this._noticeElement.classList.remove("success");
      return;
    }
    if (missingReadbackDay) {
      this._noticeElement.textContent = `${text.noDayData} ${this._notice}`;
      this._noticeElement.classList.remove("error");
      this._noticeElement.classList.remove("success");
      return;
    }
    const slots = program[this._selectedDay];
    const activeAttributes = this._targets().find(
      (target) => target.deviceId === this._selectedDevice,
    )?.state.attributes;
    this._slotSetters = [];
    slots.forEach((value, index) => {
      const slot = document.createElement("div");
      const hour = String(Math.floor(index / 2)).padStart(2, "0");
      const time = `${hour}:${index % 2 ? "30" : "00"}`;
      const endMinutes = (index + 1) * 30;
      const endHour = String(Math.floor(endMinutes / 60)).padStart(2, "0");
      const endMinute = String(endMinutes % 60).padStart(2, "0");
      const endTime = `${endHour}:${endMinute}`;
      const timeRange = `${time}-${endTime}`;
      const isActive = isActiveScheduleSlot(
        activeAttributes,
        DAYS[this._selectedDay],
        timeRange,
      );
      slot.className = isActive ? "slot active-slot" : "slot";
      slot.dataset.slot = String(index);
      slot.setAttribute("role", "slider");
      slot.setAttribute("tabindex", "0");
      slot.setAttribute("aria-valuemin", "1");
      slot.setAttribute("aria-valuemax", "3");
      const setBand = (nextValue, userChange = true) => {
        value = Math.min(3, Math.max(1, nextValue));
        slots[index] = value;
        slot.style.setProperty("--fill-height", `${(value * 100) / 3}%`);
        slot.style.setProperty(
          "--band-color",
          [
            "var(--ferroli-t1-color, var(--info-color, #3498db))",
            "var(--ferroli-t2-color, var(--warning-color, #f1c40f))",
            "var(--ferroli-t3-color, var(--error-color, #e74c3c))",
          ][value - 1],
        );
        slot.setAttribute("aria-valuenow", String(value));
        slot.setAttribute("aria-valuetext", text.bands[value - 1]);
        slot.setAttribute(
          "aria-label",
          `${time}, ${text.band} ${text.bands[value - 1]}`,
        );
        slot.title = `${time} — ${text.bands[value - 1]}`;
        if (userChange) {
          this._dirty.add(this._selectedDevice);
          this._notice = this._partialReadback.has(this._selectedDevice)
            ? text.partialRead
            : "";
          this._noticeError = false;
          this._noticeSuccess = false;
          this._noticeElement.textContent = "";
          this._noticeElement.classList.remove("error");
          this._noticeElement.classList.remove("success");
        }
      };
      setBand(value, false);
      this._slotSetters.push(setBand);
      slot.addEventListener("keydown", (event) => {
        const increments = {
          ArrowUp: 1,
          ArrowRight: 1,
          ArrowDown: -1,
          ArrowLeft: -1,
        };
        if (Object.hasOwn(increments, event.key)) {
          event.preventDefault();
          setBand(value + increments[event.key]);
        }
      });
      this._grid.append(slot);
    });
    const axis = this.shadowRoot.querySelector(".time-axis");
    axis.replaceChildren(
      ...Array.from({ length: 48 }, (_, index) => {
        const label = document.createElement("span");
        label.textContent =
          index % 4 === 0 ? `${String(index / 2).padStart(2, "0")}:00` : "";
        return label;
      }),
    );
    this._sendButton.disabled = !this._selectedDevice || this._busy;
    this._readButton.disabled = !this._selectedDevice || this._busy;
    this._readButton.title = text.read;
    this._readButton.setAttribute("aria-label", text.read);
    if (this._partialReadback.has(this._selectedDevice)) {
      this._sendButton.disabled = true;
    }
    this._noticeElement.textContent = this._notice;
    this._noticeElement.classList.toggle("error", this._noticeError);
    this._noticeElement.classList.toggle("success", this._noticeSuccess);
  }

  _setBandFromPointer(slot, clientY) {
    const bounds = slot.getBoundingClientRect();
    const position = (clientY - bounds.top) / bounds.height;
    this._slotSetters[Number(slot.dataset.slot)]?.(bandAtPosition(position));
  }

  async _refresh() {
    if (!this._selectedDevice || this._busy) {
      return;
    }
    const deviceId = this._selectedDevice;
    const target = this._targets().find((item) => item.deviceId === deviceId);
    const text = localize(this._hass);
    this._busy = true;
    this._readbackPending.add(deviceId);
    this._noticeError = false;
    this._noticeSuccess = false;
    this._notice = "";
    this._renderProgram();
    try {
      if (!target) {
        throw new Error("No schedule sensor is available for this thermostat");
      }
      await this._hass.callService("homeassistant", "update_entity", {
        entity_id: target.entityId,
      });
      this._dirty.delete(deviceId);
      this._loadDraft();
      this._notice = text.refreshed;
      this._noticeSuccess = true;
    } catch (error) {
      this._notice = `${text.refreshFailed}: ${error?.message || String(error)}`;
      this._noticeError = true;
      this._noticeSuccess = false;
    } finally {
      this._readbackPending.delete(deviceId);
      this._busy = false;
      this._renderProgram();
    }
  }

  refresh() {
    return this._refresh();
  }

  async _setProgramTemperature(entityId, temperature) {
    if (!entityId || !this._selectedDevice || this._busy) {
      return;
    }
    const text = localize(this._hass);
    this._busy = true;
    this._updateTemperatureControls(text);
    this._renderProgram();
    try {
      await this._hass.callService("number", "set_value", {
        entity_id: entityId,
        value: temperature,
      });
      this._notice = text.sent;
      this._noticeError = false;
      this._noticeSuccess = true;
    } catch (error) {
      this._notice = `${text.sendFailed}: ${error?.message || String(error)}`;
      this._noticeError = true;
      this._noticeSuccess = false;
    } finally {
      this._busy = false;
      this._updateTemperatureControls(text);
      this._renderProgram();
    }
  }

  async _send() {
    if (
      !this._selectedDevice ||
      this._busy ||
      this._partialReadback.has(this._selectedDevice)
    ) {
      return;
    }
    const text = localize(this._hass);
    const deviceId = this._selectedDevice;
    const program = this._drafts.get(deviceId);
    this._busy = true;
    this._sendButton.disabled = true;
    this._notice = "";
    this._noticeError = false;
    this._noticeSuccess = false;
    this._renderProgram();
    try {
      const result = await this._hass.callService(
        DOMAIN,
        SEND_SERVICE,
        {
          device_id: deviceId,
          program: toServiceProgram(program),
        },
        undefined,
        false,
        true,
      );
      if (result?.response?.status !== "sent") {
        throw new Error("The service did not return status sent");
      }
      this._dirty.delete(deviceId);
      this._notice = text.sent;
      this._noticeSuccess = true;
    } catch (error) {
      this._notice = `${text.sendFailed}: ${error?.message || String(error)}`;
      this._noticeError = true;
      this._noticeSuccess = false;
    } finally {
      this._busy = false;
      this._renderProgram();
    }
  }
}

class FerroliWeeklyScheduleCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  setConfig(config) {
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _render() {
    if (!this._hass || !this._config) {
      return;
    }
    if (!this._forms) {
      this.shadowRoot.innerHTML = `
        <style>
          :host { display: block; }
          .editor-field { margin-bottom: 16px; }
          .editor-field:last-child { margin-bottom: 0; }
          .field-description {
            margin: 4px 0 0;
            color: var(--secondary-text-color);
            font-size: var(--ha-font-size-s, 0.875rem);
            line-height: 1.4;
          }
        </style>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="title"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="entity"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="show_title"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="show_temperatures"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="show_active_slot"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="t1_color"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="t2_color"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="t3_color"></p>
        </div>
        <div class="editor-field">
          <ha-form></ha-form>
          <p class="field-description" data-field="active_slot_color"></p>
        </div>
      `;
      this._forms = [...this.shadowRoot.querySelectorAll("ha-form")];
      this._fieldDescriptions = Object.fromEntries(
        [...this.shadowRoot.querySelectorAll(".field-description")].map(
          (description) => [description.dataset.field, description],
        ),
      );
      this._forms.forEach((form) => {
        form.addEventListener("value-changed", (event) => {
          const config = { ...this._config, ...event.detail.value };
          if (!config.entity) {
            delete config.entity;
          }
          if (typeof config.title !== "string" || !config.title.trim()) {
            delete config.title;
          } else {
            config.title = config.title.trim();
          }
          config.show_temperatures = config.show_temperatures !== false;
          config.show_title = config.show_title !== false;
          config.show_active_slot = config.show_active_slot !== false;
          delete config.device_id;
          this._config = config;
          this.dispatchEvent(
            new CustomEvent("config-changed", {
              detail: { config },
              bubbles: true,
              composed: true,
            }),
          );
        });
      });
    }

    const targets = Object.entries(this._hass.states || {})
      .filter(([, state]) => state.attributes?.thermostat_device_id)
      .map(([entityId]) => entityId);
    const legacyEntityId = this._config.device_id
      ? Object.entries(this._hass.states || {}).find(
          ([, state]) =>
            state.attributes?.thermostat_device_id === this._config.device_id,
        )?.[0]
      : undefined;
    const entityId = this._config.entity || legacyEntityId || "";
    const includeEntities = [
      ...new Set([...targets, entityId].filter(Boolean)),
    ];
    const text = localize(this._hass);
    const fields = [
      {
        name: "title",
        label: text.customTitle,
        description: text.customTitleDescription,
        data: this._config.title || "",
        selector: { text: { multiline: false } },
      },
      {
        name: "entity",
        label: text.programSensor,
        description: text.programSensorDescription,
        data: entityId,
        selector: {
          entity: {
            include_entities: includeEntities,
            filter: [{ domain: "sensor", integration: DOMAIN }],
          },
        },
      },
      {
        name: "show_title",
        label: text.showTitle,
        description: text.showTitleDescription,
        data: this._config.show_title !== false,
        selector: { boolean: {} },
      },
      {
        name: "show_temperatures",
        label: text.showTemperatures,
        description: text.showTemperaturesDescription,
        data: this._config.show_temperatures !== false,
        selector: { boolean: {} },
      },
      {
        name: "show_active_slot",
        label: text.showActiveSlot,
        description: text.showActiveSlotDescription,
        data: this._config.show_active_slot !== false,
        selector: { boolean: {} },
      },
      ...[
        ["t1_color", text.t1Color, text.colorDescription],
        ["t2_color", text.t2Color, text.colorDescription],
        ["t3_color", text.t3Color, text.colorDescription],
        [
          "active_slot_color",
          text.activeSlotColor,
          text.activeSlotColorDescription,
        ],
      ].map(([name, label, description]) => ({
        name,
        label,
        description,
        data: this._config[name] || DEFAULT_RGB_COLORS[name],
        selector: { color_rgb: {} },
      })),
    ];
    this._forms.forEach((form, index) => {
      const { name, label, description, data, selector } = fields[index];
      form.hass = this._hass;
      form.data = { [name]: data };
      form.schema = [{ name, label, required: false, selector }];
      form.computeLabel = (schema) => schema.label;
      this._fieldDescriptions[name].textContent = description;
    });
  }
}

class FerroliWeeklyScheduleCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("ferroli-weekly-schedule-card-editor");
  }

  static getStubConfig() {
    return {};
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._card = document.createElement("ha-card");
    this._editor = document.createElement("ferroli-weekly-schedule-editor");
    this._editor.cardMode = true;
    this._card.append(this._editor);
    this.shadowRoot.append(this._card);
  }

  setConfig(config) {
    if (!config || typeof config !== "object" || Array.isArray(config)) {
      throw new Error("Card configuration must be an object");
    }
    if (config.entity !== undefined && typeof config.entity !== "string") {
      throw new Error("entity must be a string");
    }
    if (config.title !== undefined && typeof config.title !== "string") {
      throw new Error("title must be a string");
    }
    if (
      config.device_id !== undefined &&
      typeof config.device_id !== "string"
    ) {
      throw new Error("device_id must be a string");
    }
    if (
      config.show_temperatures !== undefined &&
      typeof config.show_temperatures !== "boolean"
    ) {
      throw new Error("show_temperatures must be a boolean");
    }
    if (
      config.show_title !== undefined &&
      typeof config.show_title !== "boolean"
    ) {
      throw new Error("show_title must be a boolean");
    }
    if (
      config.show_active_slot !== undefined &&
      typeof config.show_active_slot !== "boolean"
    ) {
      throw new Error("show_active_slot must be a boolean");
    }
    for (const key of Object.keys(COLOR_VARIABLES)) {
      if (config[key] !== undefined && !isValidRgbColor(config[key])) {
        throw new Error(
          `${key} must be an RGB color with three channels from 0 to 255`,
        );
      }
    }
    this._preferredEntityId = config.entity || "";
    this._legacyPreferredDeviceId = config.device_id || "";
    this._title = config.title?.trim() || "";
    this._showTitle = config.show_title !== false;
    this._showTemperatures = config.show_temperatures !== false;
    this._showActiveSlot = config.show_active_slot !== false;
    this._scheduleColors = Object.fromEntries(
      Object.keys(COLOR_VARIABLES).map((key) => [key, config[key]]),
    );
    this._editor.preferredEntityId = this._preferredEntityId;
    this._editor.legacyPreferredDeviceId = this._legacyPreferredDeviceId;
    this._editor.title = this._title;
    this._editor.showTitle = this._showTitle;
    this._editor.showTemperatures = this._showTemperatures;
    this._editor.showActiveSlot = this._showActiveSlot;
    this._editor.scheduleColors = this._scheduleColors;
  }

  set hass(hass) {
    this._hass = hass;
    this._editor.hass = hass;
  }

  getCardSize() {
    return 8;
  }

  getGridOptions() {
    return { columns: 12, rows: "auto" };
  }
}

class FerroliWeeklySchedulePanel extends HTMLElement {
  constructor() {
    super();
    this._editor = null;
    this._topBar = null;
  }

  connectedCallback() {
    if (this._topBar) {
      return;
    }
    this._topBar = document.createElement("ha-top-app-bar-fixed");
    this._topBar.backButton = true;
    this._topBar.centerTitle = false;
    this._titleElement = document.createElement("span");
    this._titleElement.slot = "title";
    this._refreshButton = document.createElement("ha-icon-button");
    this._refreshButton.slot = "actionItems";
    const refreshIcon = document.createElement("ha-icon");
    refreshIcon.icon = "mdi:refresh";
    this._refreshButton.append(refreshIcon);
    this._refreshButton.addEventListener("click", () =>
      this._editor?.refresh(),
    );
    this._helpButton = document.createElement("ha-icon-button");
    this._helpButton.slot = "actionItems";
    const helpIcon = document.createElement("ha-icon");
    helpIcon.icon = "mdi:help-circle-outline";
    this._helpButton.append(helpIcon);
    this._helpButton.href = DOCUMENTATION_URL;
    this._helpButton.target = "_blank";
    this._helpButton.rel = "noopener noreferrer";
    this._editor = document.createElement("ferroli-weekly-schedule-editor");
    this._editor.panelMode = true;
    this._topBar.append(
      this._titleElement,
      this._refreshButton,
      this._helpButton,
      this._editor,
    );
    this.append(this._topBar);
    this._updateHeader();
    if (this._hass) {
      this._editor.hass = this._hass;
    }
    if (this._narrow !== undefined) {
      this._topBar.narrow = this._narrow;
      this._editor.narrow = this._narrow;
    }
  }

  set panel(panel) {
    this._panel = panel;
    this._updateHeader();
  }

  _updateHeader() {
    if (!this._topBar) {
      return;
    }
    const text = localize(this._hass);
    this._titleElement.textContent = this._panel?.title || text.title;
    this._refreshButton.label = text.read;
    this._helpButton.label = text.documentation;
  }

  set hass(hass) {
    this._hass = hass;
    if (this._editor) {
      this._editor.hass = hass;
    }
    this._updateHeader();
  }

  set narrow(narrow) {
    this._narrow = Boolean(narrow);
    if (this._topBar) {
      this._topBar.narrow = this._narrow;
    }
    if (this._editor) {
      this._editor.narrow = this._narrow;
    }
  }
}

if (!customElements.get("ferroli-weekly-schedule-editor")) {
  customElements.define(
    "ferroli-weekly-schedule-editor",
    FerroliWeeklyScheduleEditor,
  );
}
if (!customElements.get("ferroli-weekly-schedule-card-editor")) {
  customElements.define(
    "ferroli-weekly-schedule-card-editor",
    FerroliWeeklyScheduleCardEditor,
  );
}
if (!customElements.get("ferroli-weekly-schedule")) {
  customElements.define("ferroli-weekly-schedule", FerroliWeeklyScheduleCard);
}
if (!customElements.get("ferroli-weekly-program-panel")) {
  customElements.define(
    "ferroli-weekly-program-panel",
    FerroliWeeklySchedulePanel,
  );
}

window.customCards = window.customCards || [];
if (
  !window.customCards.some((card) => card.type === "ferroli-weekly-schedule")
) {
  window.customCards.push({
    type: "ferroli-weekly-schedule",
    name: "Connect Schedule",
    description: "Edit and send a Ferroli thermostat schedule.",
    documentationURL: DOCUMENTATION_URL,
  });
}
window.FerroliWeeklyScheduleHelpers = {
  DAYS: [...DAYS],
  defaultProgram,
  isCompleteProgram,
  isValidDayProgram,
  bandAtPosition,
  isTapGesture,
  selectTargetDevice,
  selectProgramTemperatureEntity,
  todayIndex,
  millisecondsUntilNextHalfHour,
  isActiveScheduleSlot,
  toServiceProgram,
};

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
const UI_TEXT = {
  en: {
    title: "Schedule",
    customTitle: "Custom title",
    showTitle: "Show card title",
    back: "Back",
    documentation: "Open documentation",
    showTemperatures: "Show T1/T2/T3 temperature controls",
    thermostat: "Thermostat",
    programSensor: "Scheduled temperature sensor",
    day: "Day",
    send: "Send schedule",
    read: "Refresh sensor",
    refreshed: "Refresh complete.",
    cardEntityDescription: "Choose the Ferroli scheduled-temperature sensor this card should use. Selecting it hides the in-card thermostat selector.",
    legend: "Drag or tap a zone to set each half-hour. Swipe horizontally on touch to scroll.",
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
    showTitle: "Mostrar título de la tarjeta",
    back: "Volver",
    documentation: "Abrir documentación",
    showTemperatures: "Mostrar controles de temperatura T1/T2/T3",
    thermostat: "Termostato",
    programSensor: "Sensor de temperatura programada",
    day: "Día",
    send: "Confirmar programación",
    read: "Actualizar sensor",
    refreshed: "Actualización completada.",
    cardEntityDescription: "Elige el sensor Ferroli de temperatura programada que usará esta tarjeta. Al seleccionarlo, se oculta el selector interno.",
    legend: "Arrastra o toca una zona para ajustar cada media hora. Desliza horizontalmente para desplazarte.",
    noTargets: "No se encontró ningún termostato con el envío del programa activado.",
    reading: "Actualizando el sensor del termostato…",
    refreshFailed: "Error al actualizar el sensor",
    partialRead: "La programación está incompleta. Se necesitan los siete días para enviarla.",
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
    showTitle: "Mostra il titolo della scheda",
    back: "Indietro",
    documentation: "Apri la documentazione",
    showTemperatures: "Mostra i controlli temperatura T1/T2/T3",
    thermostat: "Termostato",
    programSensor: "Sensore della temperatura programmata",
    day: "Giorno",
    send: "Conferma programmazione",
    read: "Ricarica sensore",
    refreshed: "Ricarica completata.",
    cardEntityDescription: "Scegli il sensore Ferroli della temperatura programmata da usare. Selezionandolo, il selettore interno viene nascosto.",
    legend: "Trascina o tocca una zona per impostare ogni mezz'ora. Scorri in orizzontale per navigare.",
    noTargets: "Nessun termostato con invio della programmazione abilitato.",
    reading: "Aggiornamento del sensore del termostato…",
    refreshFailed: "Aggiornamento del sensore non riuscito",
    partialRead: "La programmazione è incompleta. Per inviarla servono tutti e sette i giorni.",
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
    showTitle: "Εμφάνιση τίτλου κάρτας",
    back: "Πίσω",
    documentation: "Άνοιγμα τεκμηρίωσης",
    showTemperatures: "Εμφάνιση ελέγχων θερμοκρασίας T1/T2/T3",
    thermostat: "Θερμοστάτης",
    programSensor: "Αισθητήρας προγραμματισμένης θερμοκρασίας",
    day: "Ημέρα",
    send: "Επιβεβαίωση προγράμματος",
    legend: "Σύρετε ή πατήστε μια ζώνη για κάθε μισή ώρα. Σύρετε οριζόντια για κύλιση.",
    read: "Ανανέωση αισθητήρα",
    refreshed: "Η ανανέωση ολοκληρώθηκε.",
    cardEntityDescription: "Επιλέξτε τον αισθητήρα Ferroli προγραμματισμένης θερμοκρασίας. Με την επιλογή, αποκρύπτεται ο εσωτερικός επιλογέας.",
    noTargets: "Δεν βρέθηκε θερμοστάτης με ενεργοποιημένη την αποστολή προγράμματος.",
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
    showTitle: "Pokaż tytuł karty",
    back: "Wstecz",
    documentation: "Otwórz dokumentację",
    showTemperatures: "Pokaż ustawienia temperatur T1/T2/T3",
    thermostat: "Termostat",
    programSensor: "Czujnik zaprogramowanej temperatury",
    day: "Dzień",
    send: "Zatwierdź program",
    legend: "Przeciągnij lub dotknij wybranej strefy, aby ustawić przedział. Przesuń poziomo, aby przewijać.",
    read: "Odśwież czujnik",
    refreshed: "Odświeżanie zakończone.",
    cardEntityDescription: "Wybierz czujnik Ferroli zaprogramowanej temperatury używany przez tę kartę. Po wyborze selektor termostatu zostanie ukryty.",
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
    showTitle: "Afișați titlul cardului",
    back: "Înapoi",
    documentation: "Deschideți documentația",
    showTemperatures: "Afișați comenzile de temperatură T1/T2/T3",
    thermostat: "Termostat",
    programSensor: "Senzor de temperatură programată",
    day: "Zi",
    send: "Confirmați programul",
    legend: "Trageți sau atingeți zona dorită pentru fiecare jumătate de oră. Glisați orizontal pentru derulare.",
    read: "Reîmprospătați senzorul",
    refreshed: "Reîmprospătarea s-a încheiat.",
    cardEntityDescription: "Alegeți senzorul Ferroli de temperatură programată folosit de acest card. După selectare, selectorul termostatului este ascuns.",
    noTargets: "Nu a fost găsit niciun termostat cu trimiterea programului activată.",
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
};

function defaultProgram() {
  return DAYS.map(() => Array(48).fill(2));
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
  return Object.entries(states || {}).find(
    ([entityId, state]) =>
      entityId.startsWith("number.") &&
      state.attributes?.thermostat_device_id === deviceId &&
      state.attributes?.program_temperature_band === band,
  )?.[0] || "";
}

function localize(hass) {
  const language = (hass?.locale?.language || "en").split("-")[0].toLowerCase();
  return { ...UI_TEXT.en, ...(UI_TEXT[language] || {}) };
}

function isValidDayProgram(slots) {
  return (
    Array.isArray(slots) &&
    slots.length === 48 &&
    slots.every(
      (slot) => Number.isInteger(slot) && slot >= 1 && slot <= 3,
    )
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
  return Object.fromEntries(
    DAYS.map((day, index) => [day, [...days[index]]]),
  );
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
        .back { display: none; }
        .read { margin-left: auto; }
        :host([panel-mode]) .heading {
          position: sticky;
          top: 0;
          z-index: 4;
          display: grid;
          grid-template-columns: 40px minmax(0, 1fr) 40px 40px;
          box-sizing: border-box;
          min-height: 56px;
          margin: -16px -16px 16px;
          padding: 8px 16px;
          background: var(--app-header-background-color, var(--card-background-color));
          border-bottom: 1px solid var(--divider-color);
        }
        :host([panel-mode][narrow]) .heading { margin: -12px -12px 12px; padding-inline: 12px; }
        :host([panel-mode]) .title { display: block; overflow: hidden; text-align: center; text-overflow: ellipsis; white-space: nowrap; }
        :host([panel-mode]) .back { display: grid; }
        :host([panel-mode]) .read { grid-column: 3; margin-left: 0; }
        .panel-docs { display: none; }
        :host([panel-mode]) .panel-docs { display: grid; grid-column: 4; color: inherit; text-decoration: none; }
        :host([panel-mode]) .icon-button { border: 0; background: transparent; }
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
          align-items: end;
          gap: 8px 12px;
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
        .legend { display: none; }
        .notice { box-sizing: border-box; flex: 1 1 auto; min-width: 0; height: 3.4em; margin: 0; overflow-y: auto; line-height: 1.4; }
        .notice.error { color: var(--error-color); }
        .notice.success { color: var(--success-color, var(--primary-color)); }
        .chart-layout { display: grid; grid-template-columns: 44px minmax(0, 1fr); margin-top: 12px; }
        .chart { min-width: 0; overflow-x: auto; }
        .chart-content { min-width: 1000px; }
        .levels { position: relative; z-index: 2; display: grid; grid-template-rows: repeat(3, 1fr); height: 126px; background: var(--card-background-color); }
        .level { display: flex; align-items: center; padding-left: 7px; font-size: 12px; font-weight: 600; }
        .level-t3 { background: color-mix(in srgb, var(--error-color, #e74c3c) 28%, transparent); }
        .level-t2 { background: color-mix(in srgb, var(--warning-color, #f1c40f) 28%, transparent); }
        .level-t1 { background: color-mix(in srgb, var(--info-color, #3498db) 28%, transparent); }
        .grid, .time-axis { display: grid; grid-template-columns: repeat(48, minmax(12px, 1fr)); gap: 3px; }
        .slot { box-sizing: border-box; position: relative; height: 126px; border: 1px solid var(--divider-color); border-radius: 4px; background: linear-gradient(to top, color-mix(in srgb, var(--info-color, #3498db) 28%, transparent) 0 33.33%, color-mix(in srgb, var(--warning-color, #f1c40f) 28%, transparent) 33.33% 66.66%, color-mix(in srgb, var(--error-color, #e74c3c) 28%, transparent) 66.66% 100%); cursor: ns-resize; touch-action: pan-x pan-y; }
        .slot::before { content: ""; position: absolute; bottom: 0; left: 25%; width: 50%; height: var(--fill-height); border-radius: 3px 3px 0 0; background: var(--band-color); opacity: .8; pointer-events: none; }
        .slot:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; z-index: 1; }
        .time-axis { height: 20px; margin-top: 5px; font-size: 10px; }
        .time-axis span { white-space: nowrap; }
      </style>
      <div class="content">
        <div class="heading">
          <button class="secondary icon-button back" type="button">
            <ha-icon icon="mdi:arrow-left"></ha-icon>
          </button>
          <h2 class="title"></h2>
          <button class="secondary icon-button read" type="button">
            <ha-icon icon="mdi:refresh"></ha-icon>
          </button>
          <a class="icon-button panel-docs" href="${DOCUMENTATION_URL}" target="_blank" rel="noopener noreferrer">
            <ha-icon icon="mdi:help-circle-outline"></ha-icon>
          </a>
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
        <p class="legend"></p>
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
      const target = this._dragSlots.find(({ bounds }) =>
        event.clientX >= bounds.left &&
        event.clientX <= bounds.right &&
        event.clientY >= bounds.top &&
        event.clientY <= bounds.bottom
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
    this._backButton = this.shadowRoot.querySelector(".back");
    this._panelDocsLink = this.shadowRoot.querySelector(".panel-docs");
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
      const targetChanged =
        target && target.deviceId !== this._selectedDevice;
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
      form.addEventListener("value-changed", (event) => {
        const value = Number(event.detail.value.temperature);
        if (Number.isFinite(value)) {
          this._setProgramTemperature(
            this._temperatureEntityIds[band],
            value,
          );
        }
      });
    });
    this._sendButton.addEventListener("click", () => this._send());
    this._readButton.addEventListener("click", () => this._refresh());
    this._backButton.addEventListener("click", () => window.history.back());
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
    return [...new Map(targets.map((target) => [target.deviceId, target])).values()]
      .sort((left, right) => left.name.localeCompare(right.name));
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
    this.shadowRoot.querySelector(".legend").textContent = text.legend;
    this._sendButton.textContent = text.send;
    this._readButton.setAttribute("aria-label", text.read);
    this._readButton.title = text.read;
    this._backButton.setAttribute("aria-label", text.back);
    this._backButton.title = text.back;
    this._panelDocsLink.setAttribute("aria-label", text.documentation);
    this._panelDocsLink.title = text.documentation;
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
      form.data = Number.isFinite(value) ? { temperature: value } : {};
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
    const isDeviceReadback = state?.attributes.schedule_source === "device_readback";
    if (availableDays.size || isDeviceReadback) {
      const program = defaultProgram();
      for (const index of availableDays) {
        program[index] = [...candidate[DAYS[index]]];
      }
      this._drafts.set(
        this._selectedDevice,
        program,
      );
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
    const readbackDays = this._readbackDays.get(this._selectedDevice) || new Set();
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
    this._slotSetters = [];
    slots.forEach((value, index) => {
      const slot = document.createElement("div");
      slot.className = "slot";
      slot.dataset.slot = String(index);
      slot.setAttribute("role", "slider");
      slot.setAttribute("tabindex", "0");
      slot.setAttribute("aria-valuemin", "1");
      slot.setAttribute("aria-valuemax", "3");
      const hour = String(Math.floor(index / 2)).padStart(2, "0");
      const time = `${hour}:${index % 2 ? "30" : "00"}`;
      const setBand = (nextValue, userChange = true) => {
        value = Math.min(3, Math.max(1, nextValue));
        slots[index] = value;
        slot.style.setProperty("--fill-height", `${value * 100 / 3}%`);
        slot.style.setProperty(
          "--band-color",
          ["var(--info-color, #3498db)", "var(--warning-color, #f1c40f)", "var(--error-color, #e74c3c)"][value - 1],
        );
        slot.setAttribute("aria-valuenow", String(value));
        slot.setAttribute("aria-valuetext", text.bands[value - 1]);
        slot.setAttribute("aria-label", `${time}, ${text.band} ${text.bands[value - 1]}`);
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
        const increments = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 };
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
    if (!this._form) {
      this.shadowRoot.innerHTML = `
        <style>
          :host { display: block; }
          .editor-description { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
          .description { flex: 1 1 auto; margin: 8px 0 0; color: var(--secondary-text-color); }
          .docs-link { display: grid; flex: 0 0 40px; width: 40px; height: 40px; margin-top: 8px; place-items: center; border-radius: 50%; color: var(--secondary-text-color); }
          .docs-link:hover { color: var(--primary-color); background: var(--secondary-background-color); }
          .docs-link:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
        </style>
        <ha-form></ha-form>
        <div class="editor-description">
          <p class="description"></p>
          <a class="docs-link" href="${DOCUMENTATION_URL}" target="_blank" rel="noopener noreferrer">
            <ha-icon icon="mdi:help-circle-outline"></ha-icon>
          </a>
        </div>
      `;
      this._form = this.shadowRoot.querySelector("ha-form");
      this._description = this.shadowRoot.querySelector(".description");
      this._docsLink = this.shadowRoot.querySelector(".docs-link");
      this._form.addEventListener("value-changed", (event) => {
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
    }

    this._form.hass = this._hass;
    const targets = Object.entries(this._hass.states || {})
      .filter(([, state]) => state.attributes?.thermostat_device_id)
      .map(([entityId]) => entityId);
    const legacyEntityId = this._config.device_id
      ? Object.entries(this._hass.states || {}).find(
          ([, state]) =>
            state.attributes?.thermostat_device_id === this._config.device_id,
        )?.[0]
      : undefined;
    const entityId =
      this._config.entity || legacyEntityId || "";
    const includeEntities = [...new Set([
      ...targets,
      entityId,
    ].filter(Boolean))];
    this._form.data = {
      entity: entityId,
      title: this._config.title || "",
      show_title: this._config.show_title !== false,
      show_temperatures: this._config.show_temperatures !== false,
    };
    this._description.textContent = localize(this._hass).cardEntityDescription;
    this._docsLink.setAttribute(
      "aria-label",
      localize(this._hass).documentation,
    );
    this._docsLink.title = localize(this._hass).documentation;
    this._form.schema = [
      {
        name: "title",
        label: localize(this._hass).customTitle,
        required: false,
        selector: { text: { multiline: false } },
      },
      {
        name: "entity",
        label: localize(this._hass).programSensor,
        required: false,
        selector: {
          entity: {
            include_entities: includeEntities,
            filter: [{ domain: "sensor", integration: DOMAIN }],
          },
        },
      },
      {
        name: "show_title",
        label: localize(this._hass).showTitle,
        required: false,
        selector: { boolean: {} },
      },
      {
        name: "show_temperatures",
        label: localize(this._hass).showTemperatures,
        required: false,
        selector: { boolean: {} },
      },
    ];
    this._form.computeLabel = (schema) => schema.label;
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
    this._preferredEntityId = config.entity || "";
    this._legacyPreferredDeviceId = config.device_id || "";
    this._title = config.title?.trim() || "";
    this._showTitle = config.show_title !== false;
    this._showTemperatures = config.show_temperatures !== false;
    this._editor.preferredEntityId = this._preferredEntityId;
    this._editor.legacyPreferredDeviceId = this._legacyPreferredDeviceId;
    this._editor.title = this._title;
    this._editor.showTitle = this._showTitle;
    this._editor.showTemperatures = this._showTemperatures;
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
  }

  connectedCallback() {
    if (!this._editor) {
      this._editor = document.createElement("ferroli-weekly-schedule-editor");
      this._editor.panelMode = true;
      this.append(this._editor);
      if (this._hass) {
        this._editor.hass = this._hass;
      }
      if (this._narrow !== undefined) {
        this._editor.narrow = this._narrow;
      }
    }
  }

  set hass(hass) {
    this._hass = hass;
    if (this._editor) {
      this._editor.hass = hass;
    }
  }

  set narrow(narrow) {
    this._narrow = Boolean(narrow);
    if (this._editor) {
      this._editor.narrow = this._narrow;
    }
  }
}

if (!customElements.get("ferroli-weekly-schedule-editor")) {
  customElements.define("ferroli-weekly-schedule-editor", FerroliWeeklyScheduleEditor);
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
  customElements.define("ferroli-weekly-program-panel", FerroliWeeklySchedulePanel);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === "ferroli-weekly-schedule")) {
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
  toServiceProgram,
};

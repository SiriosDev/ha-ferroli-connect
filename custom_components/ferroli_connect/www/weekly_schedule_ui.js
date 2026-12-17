const DOMAIN = "ferroli_connect";
const READ_SERVICE = "read_weekly_program";
const SEND_SERVICE = "send_weekly_program";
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
    title: "Weekly thermostat program",
    device: "Thermostat",
    chooseDevice: "Select a thermostat",
    day: "Day",
    send: "Send full week",
    read: "Read from thermostat",
    reset: "Reset week to T2",
    legend: "Click a slot to cycle T1 → T2 → T3.",
    loading: "Loading thermostat devices…",
    noTargets: "No thermostat with weekly schedule sending enabled was found.",
    newSchedule: "New local schedule starts with T2. It has not been sent.",
    loadedSchedule: "Showing the last schedule sent in this session; it is not device readback.",
    readback: "Showing the schedule read from the thermostat.",
    reading: "Reading the schedule from the thermostat…",
    partialRead: "Some days were not returned; their schedules are not shown. Reset the week before sending.",
    readFailed: "Schedule read failed",
    noDayData: "No schedule was returned for this day.",
    sent: "Sent. Device saving is not confirmed.",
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
    title: "Programa semanal del termostato",
    device: "Termostato",
    chooseDevice: "Selecciona un termostato",
    day: "Día",
    send: "Enviar semana completa",
    read: "Leer del termostato",
    reset: "Restablecer semana a T2",
    legend: "Pulsa un intervalo para alternar T1 → T2 → T3.",
    loading: "Cargando termostatos…",
    noTargets: "No se encontró ningún termostato con el envío semanal activado.",
    newSchedule: "El nuevo programa local comienza en T2. Aún no se ha enviado.",
    loadedSchedule: "Último programa enviado en esta sesión; no es una lectura del dispositivo.",
    readback: "Mostrando el programa leído del termostato.",
    reading: "Leyendo el programa del termostato…",
    partialRead: "No se recibieron algunos días; no se muestran. Restablece la semana antes de enviarla.",
    readFailed: "Error al leer el programa",
    noDayData: "No se recibió el programa de este día.",
    sent: "Enviado. No se confirma el guardado en el dispositivo.",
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
    title: "Programmazione settimanale termostato",
    device: "Termostato",
    chooseDevice: "Seleziona un termostato",
    day: "Giorno",
    send: "Invia l'intera settimana",
    read: "Leggi dal termostato",
    reset: "Reimposta la settimana su T2",
    legend: "Tocca una fascia per alternare T1 → T2 → T3.",
    loading: "Caricamento termostati…",
    noTargets: "Nessun termostato con invio settimanale abilitato.",
    newSchedule: "Il nuovo programma locale parte da T2. Non è stato inviato.",
    loadedSchedule: "Ultimo programma inviato in questa sessione; non è una lettura del dispositivo.",
    readback: "Programmazione letta dal termostato.",
    reading: "Lettura della programmazione dal termostato…",
    partialRead: "Alcuni giorni non hanno ricevuto risposta e non sono mostrati. Reimposta la settimana prima di inviarla.",
    readFailed: "Lettura della programmazione non riuscita",
    noDayData: "Nessuna programmazione ricevuta per questo giorno.",
    sent: "Inviato. Il salvataggio sul dispositivo non è confermato.",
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
    title: "Εβδομαδιαίο πρόγραμμα θερμοστάτη",
    device: "Θερμοστάτης",
    chooseDevice: "Επιλέξτε θερμοστάτη",
    day: "Ημέρα",
    send: "Αποστολή ολόκληρης εβδομάδας",
    reset: "Επαναφορά εβδομάδας σε T2",
    legend: "Πατήστε μια ζώνη για εναλλαγή T1 → T2 → T3.",
    loading: "Φόρτωση θερμοστατών…",
    noTargets: "Δεν βρέθηκε θερμοστάτης με ενεργοποιημένη την εβδομαδιαία αποστολή.",
    newSchedule: "Το νέο τοπικό πρόγραμμα ξεκινά με T2. Δεν έχει αποσταλεί.",
    loadedSchedule: "Το τελευταίο πρόγραμμα που στάλθηκε σε αυτήν τη συνεδρία· δεν είναι ανάγνωση συσκευής.",
    sent: "Στάλθηκε. Η αποθήκευση στη συσκευή δεν επιβεβαιώνεται.",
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
    title: "Tygodniowy program termostatu",
    device: "Termostat",
    chooseDevice: "Wybierz termostat",
    day: "Dzień",
    send: "Wyślij cały tydzień",
    reset: "Ustaw cały tydzień na T2",
    legend: "Kliknij przedział, aby przełączyć T1 → T2 → T3.",
    loading: "Wczytywanie termostatów…",
    noTargets: "Nie znaleziono termostatu z włączoną wysyłką harmonogramu.",
    newSchedule: "Nowy lokalny program zaczyna się od T2. Nie został wysłany.",
    loadedSchedule: "Ostatni program wysłany w tej sesji; to nie jest odczyt urządzenia.",
    sent: "Wysłano. Zapis w urządzeniu nie jest potwierdzony.",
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
    title: "Program săptămânal al termostatului",
    device: "Termostat",
    chooseDevice: "Selectați un termostat",
    day: "Zi",
    send: "Trimiteți săptămâna completă",
    reset: "Resetați săptămâna la T2",
    legend: "Apăsați un interval pentru a comuta T1 → T2 → T3.",
    loading: "Se încarcă termostatele…",
    noTargets: "Nu a fost găsit niciun termostat cu trimiterea săptămânală activată.",
    newSchedule: "Programul local nou începe cu T2. Nu a fost trimis.",
    loadedSchedule: "Ultimul program trimis în această sesiune; nu este o citire a dispozitivului.",
    sent: "Trimis. Salvarea pe dispozitiv nu este confirmată.",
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

function nextBand(value) {
  return value === 3 ? 1 : value + 1;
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
    throw new Error("A complete 7×48 program is required");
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
    this._selectedDay = 0;
    this._busy = false;
    this._readbackDays = new Map();
    this._partialReadback = new Set();
    this._readbackPending = new Set();
    this._autoReadStarted = new Set();
    this._notice = "";
    this._noticeError = false;
  }

  set hass(hass) {
    this._hass = hass;
    this._ensureMarkup();
    this._updateTargets();
  }

  set preferredDeviceId(deviceId) {
    this._preferredDeviceId = deviceId || "";
    if (this._hass) {
      this._updateTargets();
    }
  }

  _ensureMarkup() {
    if (this._deviceSelect) {
      return;
    }
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; color: var(--primary-text-color); }
        .content { padding: 16px; }
        .controls { display: flex; flex-wrap: wrap; gap: 12px; align-items: end; }
        label { display: grid; gap: 6px; min-width: 180px; }
        select, button { font: inherit; color: inherit; }
        select { min-height: 40px; padding: 6px 10px; border: 1px solid var(--divider-color); border-radius: 6px; background: var(--card-background-color); }
        button { cursor: pointer; }
        button:disabled { cursor: not-allowed; opacity: .55; }
        .action { min-height: 40px; padding: 8px 14px; border: 0; border-radius: 6px; background: var(--primary-color); color: var(--text-primary-color, white); }
        .secondary { min-height: 40px; padding: 8px 14px; border: 1px solid var(--divider-color); border-radius: 6px; background: var(--card-background-color); }
        .legend, .notice { margin: 14px 0 8px; }
        .notice.error { color: var(--error-color); }
        .grid { display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 6px; margin-top: 12px; }
        .slot { min-width: 0; min-height: 74px; padding: 5px 2px; display: flex; flex-direction: column; justify-content: end; align-items: center; gap: 5px; border: 1px solid var(--divider-color); border-radius: 6px; background: var(--card-background-color); }
        .bar { width: min(22px, 60%); border-radius: 4px 4px 1px 1px; }
        .bar-0 { height: 18px; background: var(--info-color, #3498db); }
        .bar-1 { height: 34px; background: var(--warning-color, #f1c40f); }
        .bar-2 { height: 50px; background: var(--error-color, #e74c3c); }
        .time { font-size: 11px; line-height: 1; white-space: nowrap; }
        .key { display: inline-flex; gap: 12px; flex-wrap: wrap; margin-top: 8px; }
        .key span { display: inline-flex; align-items: center; gap: 5px; }
        .swatch { display: inline-block; width: 10px; height: 10px; border-radius: 50%; }
        @media (max-width: 600px) {
          .grid { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px; }
          .slot { min-height: 66px; }
        }
      </style>
      <div class="content">
        <h2 class="title"></h2>
        <div class="controls">
          <label><span class="device-label"></span><select class="device"></select></label>
          <label><span class="day-label"></span><select class="day"></select></label>
          <button class="secondary read" type="button"></button>
          <button class="action send" type="button"></button>
          <button class="secondary reset" type="button"></button>
        </div>
        <p class="legend"></p>
        <div class="key">
          <span><i class="swatch bar-0"></i>T1 / Frost</span>
          <span><i class="swatch bar-1"></i>T2 / Economy</span>
          <span><i class="swatch bar-2"></i>T3 / Comfort</span>
        </div>
        <p class="notice" role="status"></p>
        <div class="grid"></div>
      </div>
    `;
    this._deviceSelect = this.shadowRoot.querySelector(".device");
    this._daySelect = this.shadowRoot.querySelector(".day");
    this._grid = this.shadowRoot.querySelector(".grid");
    this._sendButton = this.shadowRoot.querySelector(".send");
    this._readButton = this.shadowRoot.querySelector(".read");
    this._resetButton = this.shadowRoot.querySelector(".reset");
    this._noticeElement = this.shadowRoot.querySelector(".notice");
    this._deviceSelect.addEventListener("change", () => {
      this._selectedDevice = this._deviceSelect.value;
      this._selectedDay = 0;
      this._notice = "";
      this._loadDraft();
      this._renderProgram();
      if (this._selectedDevice && !this._autoReadStarted.has(this._selectedDevice)) {
        this._autoReadStarted.add(this._selectedDevice);
        this._read();
      }
    });
    this._daySelect.addEventListener("change", () => {
      this._selectedDay = Number(this._daySelect.value);
      this._renderProgram();
    });
    this._sendButton.addEventListener("click", () => this._send());
    this._readButton.addEventListener("click", () => this._read());
    this._resetButton.addEventListener("click", () => this._reset());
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
    const previousSelected = this._selectedDevice;
    const selected = targets.some((target) => target.deviceId === this._selectedDevice)
      ? this._selectedDevice
      : targets.some((target) => target.deviceId === this._preferredDeviceId)
        ? this._preferredDeviceId
        : targets[0]?.deviceId || "";
    this._selectedDevice = selected;

    this.shadowRoot.querySelector(".title").textContent = text.title;
    this.shadowRoot.querySelector(".device-label").textContent = text.device;
    this.shadowRoot.querySelector(".day-label").textContent = text.day;
    this.shadowRoot.querySelector(".legend").textContent = text.legend;
    this._sendButton.textContent = text.send;
    this._readButton.textContent = text.read;
    this._resetButton.textContent = text.reset;
    this._daySelect.replaceChildren(
      ...DAYS.map((day, index) => {
        const option = document.createElement("option");
        option.value = String(index);
        option.textContent = text[day] || day[0].toUpperCase() + day.slice(1);
        return option;
      }),
    );
    this._daySelect.value = String(this._selectedDay);
    this._deviceSelect.replaceChildren();
    const prompt = document.createElement("option");
    prompt.value = "";
    prompt.textContent = targets.length ? text.chooseDevice : text.loading;
    this._deviceSelect.append(prompt);
    for (const target of targets) {
      const option = document.createElement("option");
      option.value = target.deviceId;
      option.textContent = target.name;
      this._deviceSelect.append(option);
    }
    this._deviceSelect.value = selected;
    this._deviceSelect.disabled = targets.length === 0;
    this._sendButton.disabled = !selected || this._busy;
    this._readButton.disabled = !selected || this._busy;
    this._resetButton.disabled = !selected || this._busy;

    if (selected && !this._dirty.has(selected)) {
      this._loadDraft();
    }
    if (
      selected &&
      selected !== previousSelected &&
      !this._autoReadStarted.has(selected)
    ) {
      this._autoReadStarted.add(selected);
      this._read();
    }
    if (!targets.length) {
      this._notice = text.noTargets;
    }
    this._renderProgram();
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
          this._notice = localize(this._hass).readback;
        } else {
          this._partialReadback.add(this._selectedDevice);
          this._notice = localize(this._hass).partialRead;
        }
      } else {
        this._partialReadback.delete(this._selectedDevice);
        this._notice = localize(this._hass).loadedSchedule;
      }
    } else {
      this._drafts.set(this._selectedDevice, defaultProgram());
      this._readbackDays.set(this._selectedDevice, new Set());
      this._partialReadback.delete(this._selectedDevice);
      this._notice = localize(this._hass).newSchedule;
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
      return;
    }
    if (this._readbackPending.has(this._selectedDevice)) {
      this._noticeElement.textContent = text.reading;
      this._noticeElement.classList.remove("error");
      return;
    }
    if (missingReadbackDay) {
      this._noticeElement.textContent = `${text.noDayData} ${this._notice}`;
      this._noticeElement.classList.remove("error");
      return;
    }
    const slots = program[this._selectedDay];
    slots.forEach((value, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "slot";
      button.dataset.slot = String(index);
      const hour = String(Math.floor(index / 2)).padStart(2, "0");
      const time = `${hour}:${index % 2 ? "30" : "00"}`;
      button.title = `${time} — ${text.bands[value - 1]}`;
      button.setAttribute("aria-label", `${time}, ${text.band} ${text.bands[value - 1]}`);
      button.setAttribute("aria-pressed", "true");
      const bar = document.createElement("i");
      bar.className = `bar bar-${value - 1}`;
      const label = document.createElement("span");
      label.className = "time";
      label.textContent = time;
      button.append(bar, label);
      button.addEventListener("click", () => {
        slots[index] = nextBand(slots[index]);
        this._dirty.add(this._selectedDevice);
        this._notice = this._partialReadback.has(this._selectedDevice)
          ? text.partialRead
          : "";
        this._noticeError = false;
        const nextBand = slots[index];
        button.title = `${time} — ${text.bands[nextBand - 1]}`;
        button.setAttribute(
          "aria-label",
          `${time}, ${text.band} ${text.bands[nextBand - 1]}`,
        );
        bar.className = `bar bar-${nextBand - 1}`;
        this._noticeElement.textContent = "";
        this._noticeElement.classList.remove("error");
      });
      this._grid.append(button);
    });
    this._sendButton.disabled = !this._selectedDevice || this._busy;
    this._readButton.disabled = !this._selectedDevice || this._busy;
    this._resetButton.disabled = !this._selectedDevice || this._busy;
    if (this._partialReadback.has(this._selectedDevice)) {
      this._sendButton.disabled = true;
    }
    this._noticeElement.textContent = this._notice;
    this._noticeElement.classList.toggle("error", this._noticeError);
  }

  _reset() {
    if (!this._selectedDevice) {
      return;
    }
    this._drafts.set(this._selectedDevice, defaultProgram());
    this._readbackDays.set(this._selectedDevice, new Set(DAYS.map((_, i) => i)));
    this._partialReadback.delete(this._selectedDevice);
    this._dirty.add(this._selectedDevice);
    this._notice = localize(this._hass).newSchedule;
    this._noticeError = false;
    this._renderProgram();
  }

  async _read() {
    if (!this._selectedDevice || this._busy) {
      return;
    }
    const deviceId = this._selectedDevice;
    const text = localize(this._hass);
    this._busy = true;
    this._readbackPending.add(deviceId);
    this._noticeError = false;
    this._renderProgram();
    try {
      const result = await this._hass.callService(
        DOMAIN,
        READ_SERVICE,
        { device_id: deviceId, timeout: 10 },
        undefined,
        false,
        true,
      );
      const response = result?.response;
      if (!response || !["read", "partial"].includes(response.status)) {
        throw new Error("The service did not return a schedule read result");
      }
      const program = this._drafts.get(deviceId) || defaultProgram();
      const availableDays = new Set();
      for (const [index, dayName] of DAYS.entries()) {
        const slots = response.program?.[dayName];
        if (isValidDayProgram(slots)) {
          program[index] = [...slots];
          availableDays.add(index);
        }
      }
      this._drafts.set(deviceId, program);
      this._readbackDays.set(deviceId, availableDays);
      if (availableDays.size === DAYS.length) {
        this._partialReadback.delete(deviceId);
        this._notice = text.readback;
      } else {
        this._partialReadback.add(deviceId);
        const failed = Object.keys(response.errors || {});
        this._notice = failed.length
          ? `${text.partialRead} (${failed.join(", ")})`
          : text.partialRead;
      }
      this._dirty.delete(deviceId);
    } catch (error) {
      this._notice = `${text.readFailed}: ${error?.message || String(error)}`;
      this._noticeError = true;
    } finally {
      this._readbackPending.delete(deviceId);
      this._busy = false;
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
    const program = this._drafts.get(this._selectedDevice);
    this._busy = true;
    this._sendButton.disabled = true;
    this._resetButton.disabled = true;
    this._notice = "";
    this._noticeError = false;
    this._renderProgram();
    try {
      const result = await this._hass.callService(
        DOMAIN,
        SEND_SERVICE,
        {
          device_id: this._selectedDevice,
          program: toServiceProgram(program),
        },
        undefined,
        false,
        true,
      );
      if (result?.response?.status !== "sent") {
        throw new Error("The service did not return status sent");
      }
      this._dirty.delete(this._selectedDevice);
      this._notice = text.sent;
    } catch (error) {
      this._notice = `${text.sendFailed}: ${error?.message || String(error)}`;
      this._noticeError = true;
    } finally {
      this._busy = false;
      this._renderProgram();
    }
  }
}

class FerroliWeeklyScheduleCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._card = document.createElement("ha-card");
    this._editor = document.createElement("ferroli-weekly-schedule-editor");
    this._card.append(this._editor);
    this.shadowRoot.append(this._card);
  }

  setConfig(config) {
    if (!config || typeof config !== "object" || Array.isArray(config)) {
      throw new Error("Card configuration must be an object");
    }
    if (config.device_id !== undefined && typeof config.device_id !== "string") {
      throw new Error("device_id must be a string");
    }
    this._preferredDeviceId = config.device_id || "";
    this._editor.preferredDeviceId = this._preferredDeviceId;
  }

  set hass(hass) {
    this._hass = hass;
    this._editor.hass = hass;
  }

  getCardSize() {
    return 8;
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
      this.append(this._editor);
      if (this._hass) {
        this._editor.hass = this._hass;
      }
    }
  }

  set hass(hass) {
    this._hass = hass;
    if (this._editor) {
      this._editor.hass = hass;
    }
  }
}

if (!customElements.get("ferroli-weekly-schedule-editor")) {
  customElements.define("ferroli-weekly-schedule-editor", FerroliWeeklyScheduleEditor);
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
    name: "Ferroli weekly schedule",
    description: "Edit and send a Ferroli thermostat 7×48 schedule.",
  });
}
window.FerroliWeeklyScheduleHelpers = {
  DAYS: [...DAYS],
  defaultProgram,
  isCompleteProgram,
  isValidDayProgram,
  nextBand,
  toServiceProgram,
};

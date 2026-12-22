const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const sourcePath = path.join(
  __dirname,
  "..",
  "custom_components",
  "ferroli_connect",
  "www",
  "weekly_schedule_ui.js",
);
const source = fs.readFileSync(sourcePath, "utf8");
const customElements = new Map();
const window = { customCards: [] };
const document = {
  createElement: (tagName) => new MockElement(tagName),
};
class MockElement {
  constructor(tagName) {
    this.tagName = tagName;
    this.childNodes = [];
    this.listeners = new Map();
  }

  append(...children) {
    this.childNodes.push(...children);
  }

  addEventListener(eventName, listener) {
    this.listeners.set(eventName, listener);
  }
}
vm.runInNewContext(source, {
  HTMLElement: class {
    constructor() {
      this.childNodes = [];
      this.attributes = new Set();
    }

    append(...children) {
      this.childNodes.push(...children);
    }

    toggleAttribute(name, force) {
      if (force) {
        this.attributes.add(name);
      } else {
        this.attributes.delete(name);
      }
    }
  },
  customElements: {
    get: (name) => customElements.get(name),
    define: (name, value) => customElements.set(name, value),
  },
  document,
  window,
});
const helpers = window.FerroliWeeklyScheduleHelpers;

test("status messages appear after the chart without schedule-source notices", () => {
  const chartStart = source.indexOf('<div class="chart-layout">');
  const noticeAfterChart = source.indexOf(
    '<p class="notice" role="status"></p>',
    chartStart,
  );
  assert.notEqual(chartStart, -1);
  assert.ok(noticeAfterChart > chartStart);
  assert.equal(
    (source.slice(chartStart, noticeAfterChart).match(/<\/div>/g) || []).length,
    6,
  );
  assert.doesNotMatch(source, /(?:newSchedule|readback):/);
});

test("temperature edits are sent only on Enter or focusout", () => {
  const Editor = customElements.get("ferroli-weekly-schedule-editor");
  const editor = Object.create(Editor.prototype);
  const sent = [];
  editor._pendingTemperatureValues = [null, null, null];
  editor._temperatureEditing = [false, false, false];
  editor._temperatureEditEntityIds = ["", "", ""];
  editor._temperatureEntityIds = ["number.thermostat_t1", "", ""];
  editor._updateTemperatureControls = () => {};
  editor._setProgramTemperature = (entityId, temperature) => {
    sent.push([entityId, temperature]);
  };
  const edit = (type, detail = {}) =>
    editor._handleTemperatureEdit(0, { type, ...detail });

  edit("value-changed", { detail: { value: { temperature: "2" } } });
  edit("keydown", { key: "2" });
  assert.deepEqual(sent, []);

  edit("value-changed", { detail: { value: { temperature: "21" } } });
  edit("keydown", { key: "Enter" });
  edit("focusout");
  assert.deepEqual(sent, [["number.thermostat_t1", 21]]);

  edit("value-changed", { detail: { value: { temperature: "18.5" } } });
  edit("focusout");
  assert.deepEqual(sent, [
    ["number.thermostat_t1", 21],
    ["number.thermostat_t1", 18.5],
  ]);
});

test("temperature controls retain an edited value across Home Assistant updates", () => {
  const Editor = customElements.get("ferroli-weekly-schedule-editor");
  const editor = Object.create(Editor.prototype);
  const forms = [{}, {}, {}];
  editor._temperatureForms = forms;
  editor._temperatureControls = {};
  editor._selectedDevice = "thermostat";
  editor._temperatureEntityIds = ["", "", ""];
  editor._pendingTemperatureValues = [2, null, null];
  editor._temperatureEditing = [true, false, false];
  editor._temperatureEditEntityIds = ["number.thermostat_t1", "", ""];
  editor._hass = {
    states: Object.fromEntries(
      [1, 2, 3].map((band) => [
        `number.thermostat_t${band}`,
        {
          state: "19",
          attributes: {
            thermostat_device_id: "thermostat",
            program_temperature_band: band,
          },
        },
      ]),
    ),
  };

  editor._updateTemperatureControls({
    bands: ["T1", "T2", "T3"],
  });

  assert.equal(forms[0].data.temperature, 2);
  assert.equal(forms[1].data.temperature, 19);
});

test("send keeps the selected thermostat id in scope through confirmation", () => {
  const sendStart = source.indexOf("  async _send() {");
  const sendEnd = source.indexOf("\n  }\n}", sendStart);
  const sendMethod = source.slice(sendStart, sendEnd);
  assert.match(source, /const SEND_SERVICE = "set_schedule";/);
  assert.match(sendMethod, /const deviceId = this\._selectedDevice/);
  assert.match(sendMethod, /device_id: deviceId/);
  assert.match(sendMethod, /this\._dirty\.delete\(deviceId\)/);
});

test("actions use the refresh icon and keep a fixed confirmation area", () => {
  assert.match(source, /send: "Conferma programmazione"/);
  assert.match(source, /class="actions"/);
  assert.match(source, /icon="mdi:refresh"/);
  assert.match(
    source,
    /name: "day",[\s\S]*selector:\s*\{\s*select:\s*\{\s*options:/,
  );
  assert.match(source, /\.notice \{[^}]*height: 3\.4em;[^}]*overflow-y: auto;/);
  assert.match(source, /\.notice\.success \{/);
  assert.match(source, /this\._noticeSuccess = true;/);
});

test("new programs initialize to 336 local T2 slots", () => {
  const program = helpers.defaultProgram();
  assert.equal(program.length, 7);
  assert.ok(program.every((day) => day.length === 48));
  assert.ok(program.flat().every((slot) => slot === 2));
  assert.equal(helpers.isCompleteProgram(program), true);
});

test("active schedule slot follows sensor attributes and updates at the next half-hour", () => {
  assert.equal(
    helpers.isActiveScheduleSlot(
      { active_day: "sunday", active_time_range: "14:30-15:00" },
      "sunday",
      "14:30-15:00",
    ),
    true,
  );
  assert.equal(
    helpers.isActiveScheduleSlot(
      { active_day: "sunday", active_time_range: "14:30-15:00" },
      "monday",
      "14:30-15:00",
    ),
    false,
  );
  assert.equal(
    helpers.isActiveScheduleSlot(
      { active_day: "sunday", active_time_range: "14:30-15:00" },
      "sunday",
      "15:00-15:30",
    ),
    false,
  );
  assert.equal(
    helpers.millisecondsUntilNextHalfHour(
      new Date(2026, 0, 1, 14, 29, 59, 500),
    ),
    1500,
  );
  assert.match(
    source,
    /\.slot\.active-slot \{[^}]*var\(--success-color, #2e7d32\)/,
  );
  assert.match(
    source,
    /slot\.className = isActive \? "slot active-slot" : "slot"/,
  );
  assert.match(
    source,
    /setTimeout\(\(\) => \{\s*this\._renderProgram\(\);\s*this\._scheduleActiveSlotRefresh\(\);/,
  );
});

test("schedule drafts use returned days without a schedule-source attribute", () => {
  const Editor = customElements.get("ferroli-weekly-schedule-editor");
  const days = [
    "sunday",
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
  ];
  const createEditor = (attributes) => {
    const editor = Object.create(Editor.prototype);
    editor._selectedDevice = "thermostat";
    editor._dirty = new Set();
    editor._drafts = new Map();
    editor._readbackDays = new Map();
    editor._partialReadback = new Set();
    editor._notice = "";
    editor._noticeError = false;
    editor._noticeSuccess = false;
    editor._hass = { locale: { language: "en" } };
    editor._targets = () => [
      {
        deviceId: "thermostat",
        state: { attributes },
      },
    ];
    return editor;
  };
  const programDays = Object.fromEntries(
    days.map((day) => [day, Array(48).fill(1)]),
  );

  const sentCache = createEditor({
    ...programDays,
    write_status: "sent",
  });
  sentCache._loadDraft();
  assert.equal(sentCache._partialReadback.has("thermostat"), false);
  assert.equal(sentCache._readbackDays.get("thermostat").size, 7);

  const partialReadback = createEditor({
    sunday: Array(48).fill(1),
  });
  partialReadback._loadDraft();
  assert.equal(partialReadback._partialReadback.has("thermostat"), true);
  assert.deepEqual(
    Array.from(partialReadback._readbackDays.get("thermostat")),
    [0],
  );

  const noReturnedDays = createEditor({});
  noReturnedDays._loadDraft();
  assert.equal(noReturnedDays._partialReadback.has("thermostat"), false);
  assert.equal(noReturnedDays._readbackDays.get("thermostat").size, 0);
  assert.ok(
    noReturnedDays._drafts
      .get("thermostat")
      .flat()
      .every((slot) => slot === 2),
  );
});

test("chart pointer positions select the matching temperature band", () => {
  assert.deepEqual(
    [
      helpers.bandAtPosition(0),
      helpers.bandAtPosition(1 / 3),
      helpers.bandAtPosition(0.5),
      helpers.bandAtPosition(2 / 3),
      helpers.bandAtPosition(1),
      helpers.bandAtPosition(-1),
      helpers.bandAtPosition(2),
    ],
    [3, 2, 2, 1, 1, 3, 1],
  );
});

test("touch swipes scroll without changing bands while taps still select one", () => {
  assert.equal(helpers.isTapGesture(0, 0, 5, 5), true);
  assert.equal(helpers.isTapGesture(0, 0, 8, 0), false);
  assert.match(source, /\.slot \{[^}]*touch-action: pan-x pan-y;/);
  assert.match(
    source,
    /if \(event\.pointerType === "touch"\) \{[\s\S]*this\._touchGesture = \{[\s\S]*return;/,
  );
  assert.match(
    source,
    /event\.type === "pointerup"[\s\S]*this\._setBandFromPointer\(gesture\.slot, gesture\.clientY\)/,
  );
});

test("schedule titles avoid weekly wording in every supported locale", () => {
  for (const title of [
    'title: "Schedule"',
    'title: "Programación"',
    'title: "Programmazione"',
    'title: "Πρόγραμμα"',
  ]) {
    assert.ok(source.includes(title), `missing localized title: ${title}`);
  }
  assert.doesNotMatch(
    source,
    /Weekly thermostat program|Programmazione settimanale/,
  );
});

test("card picker name matches the default panel title", () => {
  assert.equal(window.customCards[0].name, "Connect Schedule");
  assert.equal(
    window.customCards[0].documentationURL,
    "https://github.com/SiriosDev/ha-ferroli-connect#card-and-panel",
  );
});

test("the selected day defaults to the local current weekday", () => {
  assert.equal(helpers.todayIndex(new Date(2024, 3, 7)), 0);
  assert.equal(helpers.todayIndex(new Date(2024, 3, 8)), 1);
});

test("card entity preference selects the sensor and hides the internal selector", () => {
  const targets = [
    { deviceId: "first", entityId: "sensor.first_program" },
    { deviceId: "second", entityId: "sensor.second_program" },
  ];
  assert.equal(
    helpers.selectTargetDevice(targets, "first", "sensor.second_program"),
    "second",
  );
  assert.equal(
    helpers.selectTargetDevice(targets, "first", "sensor.missing"),
    "first",
  );
  assert.equal(
    helpers.selectTargetDevice(targets, "first", "", "second"),
    "second",
  );
  assert.equal(helpers.selectTargetDevice(targets, "first", ""), "first");
  assert.equal(helpers.selectTargetDevice(targets, "", ""), "first");
  assert.equal(
    helpers.selectProgramTemperatureEntity(
      {
        "number.thermostat_t1": {
          attributes: {
            thermostat_device_id: "first",
            program_temperature_band: 1,
          },
        },
        "number.other_t1": {
          attributes: {
            thermostat_device_id: "second",
            program_temperature_band: 1,
          },
        },
      },
      "first",
      1,
    ),
    "number.thermostat_t1",
  );
  assert.equal(helpers.selectProgramTemperatureEntity({}, "first", 1), "");
  assert.match(source, /<ha-form class="sensor-form"><\/ha-form>/);
  assert.match(source, /<ha-form class="day-form"><\/ha-form>/);
  assert.equal((source.match(/class="temperature-form"/g) || []).length, 3);
  assert.match(source, /name: "show_temperatures"/);
  assert.match(source, /config\.show_temperatures !== false/);
  assert.match(source, /this\._hass\.callService\("number", "set_value"/);
  assert.doesNotMatch(source, /<select\b/);
  assert.match(source, /selector:\s*\{\s*select:\s*\{\s*options:/);
  assert.match(source, /ha-button class="send" appearance="accent"/);
  assert.match(source, /label: "",/);
  assert.match(source, /\.heading \{[^}]*margin-bottom: 8px;/);
  assert.match(source, /grid-template-areas: "sensor" "schedule-controls"/);
  assert.match(
    source,
    /\.schedule-controls \{[\s\S]*grid-template-columns: minmax\(0, 1fr\) minmax\(150px, 220px\)/,
  );
  assert.match(source, /\.schedule-controls \{[^}]*align-items: stretch;/);
  assert.match(
    source,
    /\.temperature-controls \{[^}]*grid-template-columns: repeat\(3, minmax\(0, 1fr\)\)/,
  );
  assert.doesNotMatch(source, /ha-form\.day-form \{ padding-bottom:/);
  assert.match(
    source,
    /@container \(max-width: 640px\) \{[\s\S]*\.schedule-controls \{ grid-template-columns: minmax\(0, 1fr\);/,
  );
  assert.match(
    source,
    /<div class="heading">[\s\S]*class="secondary icon-button read"[\s\S]*<\/div>\s*<div class="controls">/,
  );
  assert.match(
    source,
    /<div class="footer">\s*<p class="notice" role="status"><\/p>\s*<div class="actions">\s*<ha-button class="send"/,
  );
  assert.match(
    source,
    /this\._editor\.preferredEntityId = this\._preferredEntityId/,
  );
  assert.match(source, /name: "entity"/);
  assert.match(
    source,
    /include_entities: targets\.map\(\(target\) => target\.entityId\)/,
  );
  assert.match(
    source,
    /filter: \[\{ domain: "sensor", integration: DOMAIN \}\]/,
  );
  const Card = customElements.get("ferroli-weekly-schedule");
  assert.equal(Object.keys(Card.getStubConfig()).length, 0);
  assert.match(
    source,
    /getGridOptions\(\) \{\s*return \{ columns: 12, rows: "auto" \};/,
  );
  assert.equal(
    Card.getConfigElement().tagName,
    "ferroli-weekly-schedule-card-editor",
  );
});

test("card editor describes every setting in its own field", () => {
  const editorStart = source.indexOf("class FerroliWeeklyScheduleCardEditor");
  const templateStart = source.indexOf(
    "this.shadowRoot.innerHTML = `",
    editorStart,
  );
  const templateEnd = source.indexOf("\n      `;", templateStart);
  const template = source.slice(templateStart, templateEnd);
  const fieldsStart = source.indexOf("const fields = [", templateEnd);
  const fieldsEnd = source.indexOf("\n    ];", fieldsStart);
  const fields = source.slice(fieldsStart, fieldsEnd);
  for (const [field, description] of [
    ["title", "customTitleDescription"],
    ["entity", "programSensorDescription"],
    ["show_title", "showTitleDescription"],
    ["show_temperatures", "showTemperaturesDescription"],
    ["show_active_slot", "showActiveSlotDescription"],
  ]) {
    assert.match(
      template,
      new RegExp(
        `<div class="editor-field">\\s*<ha-form></ha-form>\\s*<p class="field-description" data-field="${field}"></p>\\s*</div>`,
      ),
    );
    const fieldStart = fields.indexOf(`name: "${field}"`);
    const nextField = fields.indexOf("\n      {", fieldStart + 1);
    const fieldDefinition = fields.slice(
      fieldStart,
      nextField === -1 ? undefined : nextField,
    );
    assert.notEqual(fieldStart, -1, `missing ${field} field`);
    assert.ok(
      fieldDefinition.includes(`description: text.${description},`),
      `missing description for ${field}`,
    );
  }
  for (const [field, label] of [
    ["t1_color", "t1Color"],
    ["t2_color", "t2Color"],
    ["t3_color", "t3Color"],
  ]) {
    assert.ok(template.includes(`data-field="${field}"`));
    assert.ok(
      fields.includes(`["${field}", text.${label}, text.colorDescription]`),
    );
  }
  assert.ok(template.includes('data-field="active_slot_color"'));
  assert.ok(fields.includes('"active_slot_color"'));
  assert.ok(fields.includes("text.activeSlotColorDescription"));
  assert.match(fields, /selector: \{ color_rgb: \{\} \}/);
  assert.match(
    source,
    /this\._fieldDescriptions\[name\]\.textContent = description;/,
  );
});

test("card editor accepts an optional custom title", () => {
  assert.match(source, /name: "title"/);
  assert.match(source, /selector: \{ text: \{ multiline: false \} \}/);
  assert.match(source, /data: this\._config\.title \|\| ""/);
  assert.match(source, /this\._title \|\| text\.title/);
  assert.match(source, /this\._editor\.title = this\._title/);
  assert.match(source, /this\._editor\.showTitle = this\._showTitle/);
  assert.match(
    source,
    /this\._editor\.showTemperatures = this\._showTemperatures/,
  );
  assert.match(source, /this\._editor\.showActiveSlot = this\._showActiveSlot/);
  assert.match(source, /this\._editor\.scheduleColors = this\._scheduleColors/);
  assert.match(source, /show_temperatures must be a boolean/);
  assert.match(source, /show_title must be a boolean/);
  assert.match(source, /show_active_slot must be a boolean/);
  assert.match(source, /title must be a string/);
});

test("card settings control active-time highlighting and schedule colors", () => {
  const Card = customElements.get("ferroli-weekly-schedule");
  const card = Object.create(Card.prototype);
  card._editor = {};
  const colors = {
    t1_color: [1, 2, 3],
    t2_color: [4, 5, 6],
    t3_color: [7, 8, 9],
    active_slot_color: [10, 11, 12],
  };
  card.setConfig({ show_active_slot: false, ...colors });
  assert.equal(card._editor.showActiveSlot, false);
  assert.equal(
    JSON.stringify(card._editor.scheduleColors),
    JSON.stringify(colors),
  );

  const editor = Object.create(
    customElements.get("ferroli-weekly-schedule-editor").prototype,
  );
  editor.attributes = new Set();
  const styles = new Map();
  editor.style = {
    setProperty: (name, value) => styles.set(name, value),
    removeProperty: (name) => styles.delete(name),
  };
  editor.showActiveSlot = false;
  assert.equal(editor.attributes.has("hide-active-slot"), true);
  editor.showActiveSlot = true;
  assert.equal(editor.attributes.has("hide-active-slot"), false);
  editor.scheduleColors = colors;
  assert.equal(styles.get("--ferroli-t1-color"), "rgb(1, 2, 3)");
  assert.equal(styles.get("--ferroli-active-slot-color"), "rgb(10, 11, 12)");
  editor.scheduleColors = {};
  assert.equal(styles.size, 0);
  assert.match(
    source,
    /:host\(\[hide-active-slot\]\) \.slot\.active-slot \{ border: 1px solid var\(--divider-color\); \}/,
  );
  assert.match(source, /selector: \{ color_rgb: \{\} \}/);
  assert.throws(
    () => card.setConfig({ t1_color: [256, 0, 0] }),
    /t1_color must be an RGB color/,
  );
  assert.throws(
    () => card.setConfig({ show_active_slot: "false" }),
    /show_active_slot must be a boolean/,
  );
});

test("card title is configurable and panel navigation uses the native HA toolbar", () => {
  const Editor = customElements.get("ferroli-weekly-schedule-editor");
  const editor = Object.create(Editor.prototype);
  editor.attributes = new Set();
  editor.showTitle = false;
  assert.equal(editor.attributes.has("hide-title"), true);
  editor.showTitle = true;
  assert.equal(editor.attributes.has("hide-title"), false);
  editor.panelMode = true;
  assert.equal(editor.attributes.has("panel-mode"), true);

  const Card = customElements.get("ferroli-weekly-schedule");
  const card = Object.create(Card.prototype);
  card._editor = {};
  card.setConfig({ show_title: false });
  assert.equal(card._editor.showTitle, false);

  const defaultCard = Object.create(Card.prototype);
  defaultCard._editor = {};
  defaultCard.setConfig({});
  assert.equal(defaultCard._editor.showTitle, true);

  assert.throws(
    () => defaultCard.setConfig({ show_title: "false" }),
    /show_title must be a boolean/,
  );
  assert.match(source, /:host\(\[hide-title\]\) \.title \{ display: none; \}/);
  assert.match(source, /\.read \{ margin-left: auto; \}/);
  assert.match(
    source,
    /:host\(\[panel-mode\]\) \.heading \{ display: none; \}/,
  );
  assert.match(source, /document\.createElement\("ha-top-app-bar-fixed"\)/);
  assert.match(source, /this\._topBar\.backButton = true/);
  assert.match(source, /this\._topBar\.centerTitle = false/);
  assert.match(source, /this\._refreshButton\.slot = "actionItems"/);
  assert.match(source, /this\._helpButton\.slot = "actionItems"/);
  assert.match(source, /this\._helpButton\.href = DOCUMENTATION_URL/);
  assert.match(source, /class="docs-link" href="\$\{DOCUMENTATION_URL\}"/);
  assert.match(source, /icon="mdi:help-circle-outline"/);
  assert.match(source, /name: "show_title"/);
  assert.match(source, /config\.show_title !== false/);
});

test("service payload uses named days and copies every slot", () => {
  const program = helpers.defaultProgram();
  program[0][0] = 3;
  const payload = helpers.toServiceProgram(program);
  assert.deepEqual(Object.keys(payload), Array.from(helpers.DAYS));
  assert.equal(payload.sunday.length, 48);
  assert.equal(payload.sunday[0], 3);
  assert.equal(payload.monday[0], 2);
  payload.sunday[0] = 0;
  assert.equal(program[0][0], 3);
});

test("incomplete or unsupported programs cannot be sent", () => {
  const incomplete = helpers.defaultProgram();
  incomplete[6].pop();
  assert.equal(helpers.isCompleteProgram(incomplete), false);
  assert.throws(
    () => helpers.toServiceProgram(incomplete),
    /complete 7×48 schedule/,
  );

  const invalid = helpers.defaultProgram();
  invalid[0][0] = 4;
  assert.equal(helpers.isCompleteProgram(invalid), false);
  assert.throws(
    () => helpers.toServiceProgram(invalid),
    /complete 7×48 schedule/,
  );
});

test("readback day values require exactly 48 supported bands", () => {
  const slots = Array(48).fill(3);
  assert.equal(helpers.isValidDayProgram(slots), true);
  assert.equal(helpers.isValidDayProgram(slots.slice(1)), false);
  assert.equal(helpers.isValidDayProgram([...slots.slice(0, 47), 4]), false);
});

test("panel wraps the editor in Home Assistant's native top app bar", () => {
  const Panel = customElements.get("ferroli-weekly-program-panel");
  const panel = new Panel();
  assert.equal(panel.childNodes.length, 0);

  const hass = { states: {} };
  panel.hass = hass;
  panel.narrow = true;
  panel.panel = { title: "Connect Schedule" };
  panel.connectedCallback();
  assert.equal(panel.childNodes.length, 1);
  const topBar = panel.childNodes[0];
  assert.equal(topBar.tagName, "ha-top-app-bar-fixed");
  assert.equal(topBar.backButton, true);
  assert.equal(topBar.centerTitle, false);
  assert.equal(topBar.narrow, true);
  const [title, refresh, docs, editor] = topBar.childNodes;
  assert.equal(title.slot, "title");
  assert.equal(title.textContent, "Connect Schedule");
  assert.equal(refresh.slot, "actionItems");
  assert.equal(refresh.childNodes[0].tagName, "ha-icon");
  assert.equal(refresh.childNodes[0].icon, "mdi:refresh");
  assert.equal(refresh.path, undefined);
  assert.equal(refresh.label, "Refresh sensor");
  assert.equal(docs.slot, "actionItems");
  assert.equal(
    docs.href,
    "https://github.com/SiriosDev/ha-ferroli-connect#card-and-panel",
  );
  assert.equal(docs.childNodes[0].tagName, "ha-icon");
  assert.equal(docs.childNodes[0].icon, "mdi:help-circle-outline");
  assert.equal(editor.tagName, "ferroli-weekly-schedule-editor");
  assert.equal(editor.hass, hass);
  assert.equal(editor.panelMode, true);
  assert.equal(editor.narrow, true);

  let refreshCount = 0;
  editor.refresh = () => {
    refreshCount += 1;
  };
  refresh.listeners.get("click")();
  assert.equal(refreshCount, 1);
});

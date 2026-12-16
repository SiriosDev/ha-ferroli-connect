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
const customElements = new Map();
const window = { customCards: [] };
const document = {
  createElement: (tagName) => ({ tagName }),
};
vm.runInNewContext(fs.readFileSync(sourcePath, "utf8"), {
  HTMLElement: class {
    constructor() {
      this.childNodes = [];
    }

    append(child) {
      this.childNodes.push(child);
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

test("new programs initialize to 336 local T2 slots", () => {
  const program = helpers.defaultProgram();
  assert.equal(program.length, 7);
  assert.ok(program.every((day) => day.length === 48));
  assert.ok(program.flat().every((slot) => slot === 1));
  assert.equal(helpers.isCompleteProgram(program), true);
});

test("slot selection cycles through the three bands", () => {
  assert.deepEqual([helpers.nextBand(0), helpers.nextBand(1), helpers.nextBand(2)], [
    1,
    2,
    0,
  ]);
});

test("service payload uses named days and copies every slot", () => {
  const program = helpers.defaultProgram();
  program[0][0] = 2;
  const payload = helpers.toServiceProgram(program);
  assert.deepEqual(Object.keys(payload), Array.from(helpers.DAYS));
  assert.equal(payload.sunday.length, 48);
  assert.equal(payload.sunday[0], 2);
  assert.equal(payload.monday[0], 1);
  payload.sunday[0] = 0;
  assert.equal(program[0][0], 2);
});

test("incomplete or unsupported programs cannot be sent", () => {
  const incomplete = helpers.defaultProgram();
  incomplete[6].pop();
  assert.equal(helpers.isCompleteProgram(incomplete), false);
  assert.throws(() => helpers.toServiceProgram(incomplete), /complete 7×48 program/);

  const invalid = helpers.defaultProgram();
  invalid[0][0] = 3;
  assert.equal(helpers.isCompleteProgram(invalid), false);
  assert.throws(() => helpers.toServiceProgram(invalid), /complete 7×48 program/);
});

test("readback day values require exactly 48 supported bands", () => {
  const slots = Array(48).fill(2);
  assert.equal(helpers.isValidDayProgram(slots), true);
  assert.equal(helpers.isValidDayProgram(slots.slice(1)), false);
  assert.equal(helpers.isValidDayProgram([...slots.slice(0, 47), 3]), false);
});

test("panel defers adding its editor until after custom-element construction", () => {
  const Panel = customElements.get("ferroli-weekly-program-panel");
  const panel = new Panel();
  assert.equal(panel.childNodes.length, 0);

  const hass = { states: {} };
  panel.hass = hass;
  panel.connectedCallback();
  assert.equal(panel.childNodes.length, 1);
  assert.equal(panel.childNodes[0].tagName, "ferroli-weekly-schedule-editor");
  assert.equal(panel.childNodes[0].hass, hass);
});

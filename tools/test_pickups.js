const assert = require("node:assert");
const { progressOf, pickupLines } = require("../web/pickups.js");

const report = ({ beads = 11, seeds = 4, tools = {}, text = false, boss = "next" } = {}) => ({
  prayer_beads: Array.from({ length: 40 }, (_, i) => ({ name: `Bead ${i}`, collected: beads === null ? null : i < beads })),
  gourd_seeds: Array.from({ length: 9 }, (_, i) => ({ name: `Seed ${i}`, collected: i < seeds })),
  prosthetic_tools: { owned: { Sabimaru: false, "Flame Vent": true, ...tools } },
  quantity_targets: {
    "Ashina Esoteric Text": { checkbox: true, group: "", complete: text },
    "Puppeteer Ninjutsu": { checkbox: true, group: "ninjutsu", complete: false },
    "Lapis Lazuli": { checkbox: false, group: "", have: 1 },
  },
  playthrough: { bosses: [{ name: "Lady Butterfly", status: boss }] },
});
const lines = (before, now) => pickupLines(progressOf(report(before)), progressOf(report(now)));

assert.deepEqual(lines({}, {}), []);
assert.deepEqual(lines({}, { beads: 12 }), ["Prayer Bead found, 12 of 40"]);
assert.deepEqual(lines({}, { beads: 13, seeds: 5, tools: { Sabimaru: true }, text: true, boss: "beaten" }), [
  "2 Prayer Beads found, 13 of 40",
  "Gourd Seed found, 5 of 9",
  "Prosthetic Tool fitted, 2 of 2",
  "Esoteric Text found, 1 of 1",
  "Lady Butterfly beaten",
]);
assert.deepEqual(lines({ beads: 12 }, { beads: 11 }), []);
assert.deepEqual(lines({ beads: null, boss: "unknown" }, { beads: 12, boss: "beaten" }), []);
assert.deepEqual(lines({ boss: "beaten" }, { boss: "next" }), []);
console.log("pickups: ok");

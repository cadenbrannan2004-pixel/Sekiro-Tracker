const assert = require("node:assert");
const { progressOf, newFinds, pickupText, createPickups } = require("../web/pickups.js");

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
const read = (options) => progressOf(report(options));
const text = (before, now, earlier) => {
  const finds = newFinds(read(before), read(now));
  return finds.length ? pickupText(finds, read(now), earlier) : "";
};
const everything = { beads: 13, seeds: 5, tools: { Sabimaru: true }, text: true, boss: "beaten" };

assert.equal(text({}, {}), "");
assert.equal(text({}, { beads: 12 }), "Prayer Bead found, 12 of 40.");
assert.equal(text({}, { beads: 12 }, 3), "Prayer Bead found, 12 of 40. And 3 more.");
assert.equal(text({}, { beads: 13 }), "2 Prayer Beads found, 13 of 40.");
assert.equal(text({}, everything), "2 Prayer Beads found, 13 of 40. And 4 more.");
assert.equal(text({}, { boss: "beaten" }), "Lady Butterfly beaten.");
assert.equal(text({}, { text: true }), "Esoteric Text found, 1 of 1.");
assert.equal(text({ beads: 12 }, { beads: 11 }), "");
assert.equal(text({ beads: null, boss: "unknown" }, { beads: 12, boss: "beaten" }), "");

const pickups = createPickups();
const finds = (key, beads) => pickups.read(key, read({ beads })).length;
assert.deepEqual([5, 3, 5, 6].map((beads) => finds("a", beads)), [0, 0, 0, 1]);
assert.deepEqual([finds("b", 1), finds("b", 2)], [0, 1]);
assert.deepEqual([finds("a", 9), finds("a", 10)], [0, 1]);
pickups.reset();
assert.deepEqual([finds("a", 12), finds("a", 13)], [0, 1]);
console.log("pickups: ok");

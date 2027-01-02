const assert = require("node:assert");
const { areaKey, spoilersIn, reachedKeys, createSpoilers } = require("../web/spoilers.js");

const boss = (id, region, status) => ({ id, region, status });
const entry = ({ bosses = [], areas = [], beads = [], ng = 0 } = {}) => ({
  stats: { ng_plus: ng },
  report: { playthrough: { bosses }, areas, prayer_beads: beads, gourd_seeds: [] },
});
const reached = (...args) => [...reachedKeys(...args)].sort();

assert.deepEqual(reached(), []);
assert.deepEqual(reached(entry({ areas: [{ id: "castle", found: 1 }, { id: "depths", found: 0 }] })), ["area:castle"]);
assert.deepEqual(reached(entry({ beads: [{ region: "Ashina Depths", collected: true }, { region: "Senpou Temple", collected: null }] })), ["area:depths"]);
assert.deepEqual(reached(entry({ bosses: [boss("genichiro", "Ashina Castle", "next")] })), []);
assert.deepEqual(reached(entry({ areas: [{ id: "castle", found: 1 }], bosses: [boss("genichiro", "Ashina Castle", "next"), boss("emma", "Ashina Castle", "choice")] })), ["area:castle", "boss:genichiro"]);
assert.deepEqual(reached(entry({ bosses: [boss("gyoubu", "Ashina Outskirts", "beaten")] })), ["area:outskirts", "boss:gyoubu"]);
assert.deepEqual(reached(entry(), { required: [{ id: "lady_butterfly", region: "Hirata Estate", defeated: true }, { id: "gyoubu", region: "Ashina Outskirts", defeated: null }] }), ["area:hirata", "boss:lady_butterfly"]);
assert.ok(reached(entry({ bosses: [boss("divine_dragon", "Fountainhead Palace", "beaten")] })).includes("area:final_invasion"));
assert.deepEqual(reached(undefined, {}, ["shura"]), ["ending:shura"]);
const later = reached(entry({ ng: 1 }));
assert.ok(later.includes("boss:isshin_ashina") && later.includes("area:fountainhead") && !later.some((key) => key.startsWith("ending:")));

assert.equal(areaKey("Senpou Temple"), areaKey("Senpou Temple, Mt. Kongo"));
assert.deepEqual(spoilersIn("Great Serpent Shrine"), []);
assert.deepEqual(spoilersIn("Attic Chest, Ashina Castle Gate"), []);
assert.deepEqual(spoilersIn("Emma's Medicine: Potency"), []);
assert.deepEqual(spoilersIn("Sword Saint, Isshin Ashina"), ["boss:isshin_sword_saint"]);
assert.deepEqual(spoilersIn("Senpou Leaping Kicks"), ["area:senpou"]);

const spoilers = createSpoilers();
assert.ok(!spoilers.isHidden("boss:emma") && !spoilers.isHidden("text:Beat the Divine Dragon"));
spoilers.update(true, new Set(["boss:gyoubu"]));
assert.ok(spoilers.isHidden("boss:emma") && !spoilers.isHidden("boss:gyoubu"));
assert.ok(spoilers.isHidden("text:Beat the Divine Dragon") && !spoilers.isHidden("text:Beat Gyoubu") && !spoilers.isHidden("text:Sabimaru"));
spoilers.show("text:Beat the Divine Dragon");
assert.ok(!spoilers.isHidden("text:Beat the Divine Dragon") && spoilers.isHidden("boss:divine_dragon"));
spoilers.show("boss:divine_dragon");
assert.ok(!spoilers.isHidden("text:The Divine Dragon is here"));

const assert = require("node:assert");
const { accountText, neededText, foundText, placeStatus, runText, pickupsReset } = require("../web/material_text.js");

const place = (found, total = 1, status = found === total ? "found" : "not_found", after = "") => ({ found, total, status, after });
const run = (...places) => ({
  found: places.some((p) => p.found === null) ? null : places.reduce((sum, p) => sum + p.found, 0),
  areas: [{ places }],
});
const needed = (amount, atLeast, readable = true) => neededText({ needed: 10, collected: { amount, at_least: atLeast, readable } });

const laterRun = run(place(0), place(0, 3), place(0, 2));
assert.equal(accountText({ total: 21, at_least: true }), "At least 21");
assert.equal(runText(laterRun), "0 of 6 found");
assert.equal(pickupsReset(laterRun, { total: 21 }, 2), true);
assert.equal(needed(7, true), "At least 7 of 10");

const firstRun = run(place(1), place(1, 3), place(2, 2));
assert.equal(accountText({ total: 4, at_least: false }), "4");
assert.equal(runText(firstRun), "4 of 6 found");
assert.equal(pickupsReset(firstRun, { total: 9 }, 0), false);
assert.equal(pickupsReset(firstRun, { total: 9 }, undefined), false);
assert.equal(pickupsReset(firstRun, { total: 4 }, 1), false);
assert.deepEqual(foundText([place(1), place(2, 2)]), { text: "3 of 3 found", mark: "yes" });
assert.equal(foundText([place(1), place(0)]).mark, "part");

const unknown = (total) => place(null, total, "unknown");
assert.equal(runText(run(unknown(1), unknown(5))), "unknown");
assert.equal(foundText([unknown(2)]).mark, "unknown");
assert.equal(runText(run(place(1), unknown(2))), "1 of 3 found · 2 unknown");
assert.equal(pickupsReset(run(unknown(1), unknown(5)), { total: 21 }, 2), false);
assert.equal(pickupsReset(run(place(1), unknown(2)), { total: 21 }, 2), false);
assert.equal(accountText({ total: null, at_least: true }), "Unknown");
assert.equal(accountText(undefined), "Unknown");
assert.equal(accountText({ total: 0, at_least: true }), "None recorded");
assert.equal(accountText({ total: 0, at_least: false }), "0");
assert.equal(needed(null, true, false), "Unknown");
assert.equal(needed(0, true, false), "Unknown");
assert.equal(needed(0, true), "None seen yet");
assert.equal(needed(0, false), "0 of 10");
assert.equal(needed(12, true), "All 10");

assert.equal(runText(run(place(1), place(1, 3, "closed"), place(0, 2, "closed"))), "2 of 6 found · 4 cut off");
assert.equal(placeStatus(place(0, 1, "closed")), "Cut off this run");
assert.equal(placeStatus(place(0, 1, "later", "Divine Dragon")), "Opens after Divine Dragon");
assert.equal(placeStatus(place(0, 1, "choice")), "Depends on a choice");
assert.equal(placeStatus(place(0, 1, "unknown")), "May be cut off");
assert.equal(placeStatus(unknown(1)), "Unknown");
assert.equal(placeStatus(place(0)), "");
assert.equal(placeStatus(place(1)), "");
console.log("material text: ok");

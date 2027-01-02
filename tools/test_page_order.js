const assert = require("node:assert");
const { fullOrder } = require("../web/page_order.js");

const normal = ["run", "beads", "tools", "skills", "endings"];
const order = (...saved) => fullOrder(saved, normal).join(" ");

assert.equal(order(), "run beads tools skills endings");
assert.equal(order("endings", "skills", "tools", "beads", "run"), "endings skills tools beads run");
assert.equal(order("endings", "tools", "run", "beads"), "endings tools skills run beads");
assert.equal(order("endings", "beads", "tools", "skills"), "run endings beads tools skills");
assert.equal(order("beads", "settings", "beads", "", "nonsense", "run"), "beads tools skills endings run");
console.log("page order: ok");

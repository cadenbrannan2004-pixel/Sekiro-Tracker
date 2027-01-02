const assert = require("node:assert");
const { createPoller, controlId } = require("../web/poll.js");

const wait = (ms) => new Promise((done) => setTimeout(done, ms));

async function slowThenFast() {
  const replies = [["NG+1", 60], ["NG+2", 1], ["NG+3", 1]];
  const shown = [];
  let open = 0;
  const poller = createPoller({
    read: async () => {
      assert.equal(++open, 1, "two reads overlapped");
      const [value, ms] = replies.shift() ?? ["NG+3", 1];
      await wait(ms);
      open--;
      return value;
    },
    apply: (value) => shown.push(value),
    edits: () => 0,
    idle: async () => {},
    delay: () => 5,
  });
  poller.refresh();
  await wait(10);
  poller.refresh();
  await wait(150);
  assert.deepEqual(shown.slice(0, 3), ["NG+1", "NG+2", "NG+3"]);
}

async function editDuringRead() {
  let saved = "old";
  let edits = 0;
  let lastEdit = Promise.resolve();
  const shown = [];
  const poller = createPoller({
    read: async () => {
      const value = saved;
      await wait(20);
      return value;
    },
    apply: (value) => shown.push(value),
    edits: () => edits,
    idle: () => lastEdit,
    delay: () => 1000,
  });
  const done = poller.refresh();
  await wait(5);
  edits++;
  lastEdit = wait(40).then(() => { saved = "new"; });
  await done;
  assert.deepEqual(shown, ["new"]);
}

async function keepsGoingAfterAnError() {
  let reads = 0;
  const poller = createPoller({
    read: async () => { reads++; return null; },
    apply: () => { if (reads === 1) throw new Error("bad data"); },
    edits: () => 0,
    idle: async () => {},
    delay: () => 5,
  });
  await poller.refresh().catch(() => {});
  await wait(40);
  assert.ok(reads > 1);
}

function controlsBelongToOneCharacter() {
  const mine = controlId("name", "0", { id: "a" });
  assert.equal(controlId("name", "0", { id: "a", name: "New name" }), mine);
  assert.notEqual(controlId("name", "0", { id: "b" }), mine);
  assert.notEqual(controlId("name", "0", undefined), mine);
  assert.notEqual(controlId("name", "1", { id: "a" }), mine);
}

(async () => {
  controlsBelongToOneCharacter();
  await slowThenFast();
  await editDuringRead();
  await keepsGoingAfterAnError();
  console.log("poll ok");
  process.exit(0);
})().catch((error) => {
  console.error(error);
  process.exit(1);
});

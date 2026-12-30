function createPoller({ read, apply, edits, idle, delay }) {
  let timer = null;
  let running = false;
  let again = false;

  function schedule() {
    clearTimeout(timer);
    if (!running) timer = setTimeout(refresh, delay());
  }

  async function refresh() {
    again = running;
    if (running) return;
    clearTimeout(timer);
    running = true;
    try {
      do {
        again = false;
        await idle();
        const before = edits();
        const result = await read();
        if (edits() === before) apply(result);
        else again = true;
      } while (again);
    } finally {
      running = false;
      schedule();
    }
  }

  return { refresh, schedule };
}

function controlId(kind, slot, character) {
  return `${kind}-${slot}-${character?.id ?? "none"}`;
}

if (typeof module !== "undefined") module.exports = { createPoller, controlId };

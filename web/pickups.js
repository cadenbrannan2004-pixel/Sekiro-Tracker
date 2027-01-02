const KINDS = {
  beads: ["Prayer Bead", "Prayer Beads", "found"],
  gourds: ["Gourd Seed", "Gourd Seeds", "found"],
  tools: ["Prosthetic Tool", "Prosthetic Tools", "fitted"],
  texts: ["Esoteric Text", "Esoteric Texts", "found"],
  ninjutsu: ["Ninjutsu", "Ninjutsu", "found"],
};

function progressOf(report) {
  const byName = (rows) => Object.fromEntries(rows.map(({ name, collected }) => [name, collected]));
  const targets = (group) => Object.fromEntries(Object.entries(report.quantity_targets)
    .filter(([, target]) => target.checkbox && target.group === group)
    .map(([name, target]) => [name, target.complete]));
  return {
    beads: byName(report.prayer_beads),
    gourds: byName(report.gourd_seeds),
    tools: report.prosthetic_tools.owned,
    texts: targets(""),
    ninjutsu: targets("ninjutsu"),
    bosses: Object.fromEntries((report.playthrough?.bosses ?? [])
      .map(({ name, status }) => [name, status === "unknown" ? null : status === "beaten"])),
  };
}

function newFinds(before, now) {
  return Object.keys(now).flatMap((kind) => Object.keys(now[kind])
    .filter((name) => before[kind][name] === false && now[kind][name] === true)
    .map((name) => ({ kind, name })));
}

function pickupText(finds, now, earlier = 0) {
  const { kind, name } = finds[0];
  const same = kind === "bosses" ? 1 : finds.filter((find) => find.kind === kind).length;
  const more = finds.length - same + earlier;
  let text = `${name} beaten.`;
  if (kind !== "bosses") {
    const [one, many, verb] = KINDS[kind];
    const all = Object.values(now[kind]);
    text = `${same === 1 ? one : `${same} ${many}`} ${verb}, ${all.filter((have) => have === true).length} of ${all.length}.`;
  }
  return more ? `${text} And ${more} more.` : text;
}

function createPickups() {
  const seen = {};
  let last = null;
  return {
    isFor: (key) => last === null || last.key === key,
    reset() { last = null; },
    read(key, now) {
      const known = seen[key] ??= new Set();
      const id = ({ kind, name }) => `${kind}:${name}`;
      const finds = last?.key === key ? newFinds(last.now, now).filter((find) => !known.has(id(find))) : [];
      for (const kind of Object.keys(now)) {
        for (const [name, have] of Object.entries(now[kind])) if (have === true) known.add(id({ kind, name }));
      }
      last = { key, now };
      return finds;
    },
  };
}

if (typeof module !== "undefined") module.exports = { progressOf, newFinds, pickupText, createPickups };

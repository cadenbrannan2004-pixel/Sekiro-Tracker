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

function pickupLines(before, now) {
  const fresh = (kind) => Object.keys(now[kind]).filter((name) => before[kind][name] === false && now[kind][name] === true);
  const lines = Object.entries(KINDS).flatMap(([kind, [one, many, verb]]) => {
    const count = fresh(kind).length;
    if (!count) return [];
    const all = Object.values(now[kind]);
    return `${count === 1 ? one : `${count} ${many}`} ${verb}, ${all.filter((have) => have === true).length} of ${all.length}`;
  });
  return [...lines, ...fresh("bosses").map((name) => `${name} beaten`)];
}

if (typeof module !== "undefined") module.exports = { progressOf, pickupLines };

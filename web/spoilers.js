const BOSS_WORDS = {
  gyoubu: /Gyoubu/,
  lady_butterfly: /Butterfly/,
  genichiro: /Genichiro/,
  folding_screen_monkeys: /Folding Screen Monkeys/,
  guardian_ape: /Guardian Ape/,
  corrupted_monk_ghost: /Corrupted Monk/,
  headless_ape: /Headless Ape|Dual Ape/,
  great_shinobi_owl: /\bOwl\b/,
  owl_father: /Owl \(Father\)|Father's Bell Charm/,
  true_corrupted_monk: /True Corrupted Monk/,
  divine_dragon: /Divine Dragon/,
  demon_of_hatred: /Demon of Hatred|Flames of Hatred/,
  isshin_sword_saint: /Sword Saint/,
  emma: /Emma, the Gentle Blade|(?:fight|beat|miss) Emma/i,
  isshin_ashina: /(?<!Sword Saint, )Isshin Ashina/,
  great_serpent: /Great Serpent(?! Shrine)/,
  great_colored_carp: /Great (?:Colored )?Carp/,
  guardian_ape_severed: /Guardian Ape \(Mortal Blade\)|Immortality Severed/,
};

const SPOILER_AREAS = {
  outskirts: { names: ["Ashina Outskirts", "Dilapidated Temple"], words: /Ashina Outskirts|Outskirts Wall/ },
  hirata: { names: ["Hirata Estate"], words: /Hirata/ },
  castle: { names: ["Ashina Castle", "Ashina Reservoir"], words: /Ashina Castle(?! Gate)|Upper Tower|castle roof/ },
  dungeon: { names: ["Abandoned Dungeon"], words: /Abandoned Dungeon|Underground Waterway|Bottomless Hole/ },
  senpou: { names: ["Senpou Temple", "Senpou Temple, Mt. Kongo"], words: /Senpou|Shugendo/ },
  valley: { names: ["Sunken Valley"], words: /Sunken Valley|Gun Fort|Riven Cave|Bodhisattva Valley|Under-Shrine Valley/ },
  depths: { names: ["Ashina Depths"], words: /Ashina Depths|Mibu Village|Hidden Forest|Poison Pool|Water Mill|Wedding Cave/ },
  first_invasion: {
    names: ["Ashina Castle (First Invasion)"],
    words: /invasion|invaded|attacked|first attack/i,
    bosses: ["great_shinobi_owl", "emma"],
  },
  second_visit: { names: ["Hirata Estate (Second Visit)"], words: /second visit/i },
  fountainhead: { names: ["Fountainhead Palace"], words: /Fountainhead|Palace|Mibu Manor|Vermilion Bridge|Feeding Grounds|Flower Viewing|Great Sakura/ },
  final_invasion: {
    names: ["Ashina Castle (Final Invasion)"],
    words: /final invasion|second (?:time|attack)/i,
    bosses: ["divine_dragon", "demon_of_hatred", "isshin_sword_saint"],
  },
};

const ENDING_WORDS = {
  return: /Return Ending|"Return" ending|Dragon's Homecoming/i,
  purification: /Purification/,
  immortal_severance: /Immortal Severance/,
  shura: /Shura/,
};

const SPOILER_WORDS = Object.entries({
  ...Object.fromEntries(Object.entries(BOSS_WORDS).map(([id, words]) => [`boss:${id}`, words])),
  ...Object.fromEntries(Object.entries(SPOILER_AREAS).map(([id, { words }]) => [`area:${id}`, words])),
  ...Object.fromEntries(Object.entries(ENDING_WORDS).map(([id, words]) => [`ending:${id}`, words])),
});

const AREA_KEYS = new Map(Object.entries(SPOILER_AREAS).flatMap(([id, { names }]) => names.map((name) => [name, `area:${id}`])));

const areaKey = (name) => AREA_KEYS.get(name) ?? `text:${name}`;

const spoilersIn = (text) => SPOILER_WORDS.filter(([, words]) => words.test(text)).map(([key]) => key);

function reachedKeys({ report, stats } = {}, bosses = {}, endingsDone = []) {
  const reached = new Set(endingsDone.map((id) => `ending:${id}`));
  const account = [...(bosses.required ?? []), ...(bosses.hidden ?? [])];
  if (stats?.ng_plus > 0) {
    for (const [key] of SPOILER_WORDS) if (!key.startsWith("ending:")) reached.add(key);
    return reached;
  }
  const run = report?.playthrough?.bosses ?? [];
  const beaten = [...account.filter((boss) => boss.defeated === true), ...run.filter((boss) => boss.status === "beaten")];
  for (const { id, region } of beaten) reached.add(`boss:${id}`).add(areaKey(region));
  for (const [id, { bosses: after = [] }] of Object.entries(SPOILER_AREAS)) {
    if (after.some((boss) => reached.has(`boss:${boss}`))) reached.add(`area:${id}`);
  }
  for (const item of [...(report?.prayer_beads ?? []), ...(report?.gourd_seeds ?? [])]) {
    if (item.collected === true) reached.add(areaKey(item.region));
  }
  for (const area of report?.areas ?? []) if (area.found) reached.add(`area:${area.id}`);
  for (const { id, region, status } of run) {
    if (status === "next" && reached.has(areaKey(region))) reached.add(`boss:${id}`);
  }
  return reached;
}

function createSpoilers() {
  const shown = new Set();
  let on = false;
  let reached = new Set();
  const isHidden = (key) => {
    if (!on || reached.has(key) || shown.has(key)) return false;
    return key.startsWith("text:") ? spoilersIn(key.slice(5)).some(isHidden) : true;
  };
  return {
    isHidden,
    wasShown: (key) => shown.has(key),
    show: (key) => shown.add(key),
    update(now, keys) { on = now; reached = keys; },
    version: () => (on ? JSON.stringify([...reached, "shown", ...shown]) : ""),
  };
}

if (typeof module !== "undefined") module.exports = { areaKey, spoilersIn, reachedKeys, createSpoilers };

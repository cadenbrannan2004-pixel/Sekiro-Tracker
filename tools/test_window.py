import ctypes
import json
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from pathlib import Path

import webview
from flask import request
from werkzeug.serving import make_server

from sekiro_tracker import app_settings, app_window, server, tracker

LINKED = ["lapis-lazuli", "phantom-kunai", "pine-resin-ember", "malcontents-ring"]

CHECK_LINKS = """(() => {
  const LINKED = %s;
  const shown = (selector) => [...document.querySelectorAll(selector)].filter((el) => el.checkVisibility());
  const go = (page) => { location.hash = `#/${page}`; showPage(); };
  const open = (id) => { document.getElementById(id).closest("details").open = true; };
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(what); };
  const crowded = () => [...document.querySelectorAll("li")].filter((li) =>
    [...li.querySelectorAll("a[data-video-key]")].filter((a) => a.closest("li") === li).length > 1);
  const owl = `[id="video-boss:owl_father"]`;

  for (const mode of ["inline", "youtube"]) {
    root.dataset.videos = mode;
    openWarnings.clear();
    for (const details of document.querySelectorAll("details")) details.open = false;
    renderAll();
    go("run");
    expect(`${mode}: the home page shows links before anything is opened`, !shown(".page :is(a[data-video-key], .pictures)").length);
    expect(`${mode}: the story choice has no link`, document.querySelector(`[id="video-choice:owl"]`));
    open("area-castle");
    expect(`${mode}: an opened area shows no idol links`, shown(`[id="video-idol:11110006"]`).length === 1);
    open("warning-run-choice");
    expect(`${mode}: the opened choice shows no link`, shown(`[id="video-choice:owl"]`).length === 1);
    go("bosses");
    expect(`${mode}: a boss with a warning shows its link early`, !shown(owl).length);
    open("warning-boss-owl_father");
    expect(`${mode}: an opened boss warning shows no link`, shown(owl).length === 1);
    expect(`${mode}: a row has more than one play button`, !crowded().length);
  }
  root.dataset.videos = "inline";
  go("farming");
  const picker = document.getElementById("farm-route");
  const linked = [...document.querySelectorAll("#farm-items a")].map((a) => a.getAttribute("href"));
  expect("farming: the links to what can't be farmed are wrong", linked.join() === LINKED.map((key) => `#/materials/${key}`).join());
  for (const { key } of farming.materials.filter((item) => !LINKED.includes(item.key))) {
    document.getElementById(`farm-${key}`).click();
    const routes = allRoutes(key);
    expect(`farming ${key}: no route`, routes.length);
    expect(`farming ${key}: it isn't the picked item`, farmItem === key && document.getElementById("farm-title").textContent === farming.items[key]);
    expect(`farming ${key}: the routes to pick from are wrong`, shown("#farm-route").length === (routes.length > 1 ? 1 : 0) && picker.options.length === routes.length);
    for (const { id, stage } of routes) {
      picker.value = id;
      picker.dispatchEvent(new Event("change"));
      const what = `farming ${key}, ${id}`;
      const frames = shown(".route .farm-video iframe");
      expect(`${what}: not exactly one route with its own video`, shown(".route").length === 1 && frames.length === 1 && frames[0].src === embedUrl(LINKS[`farm:${id}`].video, false));
      expect(`${what}: no summary`, shown(".route-summary").length === 1 && document.querySelector(".route-summary").textContent.trim());
      expect(`${what}: its stage isn't shown`, document.getElementById("farm-when").textContent.toLowerCase().startsWith(stage));
      expect(`${what}: the story warning belongs to late routes only`, shown(`[data-warning="farm-stage:late"]`).length === (stage === "late" ? 1 : 0));
      expect(`${what}: a route says for certain that it ends`, [...document.querySelectorAll(`.route [data-warning="farm:${id}"] summary`)].every((line) =>
        line.textContent === "May change later in the game" && line.getAttribute("aria-label").startsWith(`${line.textContent}: `)));
      expect(`${what}: a drop has no name`, [...document.querySelectorAll(".drops li")].every((li) => li.textContent.trim()));
    }
  }
  root.dataset.videos = "youtube";
  renderAll();
  document.getElementById("farm-skill-xp").click();
  expect("farming: no YouTube button when videos open there", shown(".farm-watch").length === 1 && !document.querySelector(".farm-video"));
  root.dataset.videos = "inline";
  renderAll();
  go("endings");
  expect("farming: a video stays loaded on another page", !document.querySelector(".farm-video iframe"));
  const bell = document.querySelector(`[id="video-step:purification_bell_charm"]`);
  expect("the boxes can be ticked without a known account", bell.closest("li").nextElementSibling.querySelector("input").disabled);
  bell.classList.add("playing");
  const { next } = videoStops();
  expect("Tab after a video lands on a box that can't be used", next && !next.disabled && next.tabIndex >= 0);
  bell.classList.remove("playing");
  bell.scrollIntoView();
  const before = scrollY;
  endingsKey = null;
  renderEndings();
  expect("ticking an ending step moves the page", before > 0 && scrollY === before);
  const doomed = document.querySelector(`[id="video-step:purification_bell_charm"]`);
  doomed.id = "gone-after-redraw";
  doomed.focus();
  endingsKey = null;
  renderAll();
  const heading = document.querySelector(`[data-page="endings"] h2`);
  const { top, bottom } = heading.getBoundingClientRect();
  expect("focus moves to a heading that is off screen", document.activeElement === heading && top >= 0 && bottom <= innerHeight);
  for (const size of ["130", "90", "100"]) {
    applySetting.textSize(size);
    const big = (what) => `text size ${size}: ${what}`;
    expect(big("the page didn't scale"), Math.abs(topbar.getBoundingClientRect().height / topbar.offsetHeight - size / 100) < 0.02);
    expect(big("the sidebar doesn't suit the width"), root.classList.contains("narrow") === innerWidth <= 9 * size);
    for (const { page } of [...document.querySelectorAll("[data-page]")].map((el) => el.dataset)) {
      go(page);
      expect(big(`${page} is wider than the window`), root.scrollWidth <= root.clientWidth);
    }
    go("beads");
    openVideoKey = document.querySelector("[data-page=beads] a[data-video-key]").dataset.videoKey;
    player.hidden = false;
    document.querySelector("[data-page=beads] details")?.setAttribute("open", "");
    placeVideo();
    const slot = document.querySelector(".video-slot")?.getBoundingClientRect();
    const over = player.getBoundingClientRect();
    expect(big("the video isn't in its place"), slot && ["top", "left", "width"].every((side) => Math.abs(slot[side] - over[side]) < 2));
    closeVideo();
  }
  document.querySelector(`[id="pictures-page:beads"]`).click();
  return JSON.stringify(problems);
})()""" % json.dumps(LINKED)

CHECK_SPOILERS = """(() => {
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(`hide spoilers: ${what}`); };
  const start = openPage;
  const startItem = farmItem;
  const data = lastData;
  const saved = structuredClone(data);
  const report = Object.values(saved.slots)[0].report;
  const open = (page) => { location.hash = `#/${page}`; showPage(); };
  const pageText = () => [...document.querySelectorAll(".page :not(script, footer, footer *)")]
    .filter((el) => !el.closest("[data-shown]") && !el.closest(".ending")?.querySelector("h3 [data-shown]") && (el.checkVisibility() || el.closest("select")?.checkVisibility()))
    .flatMap((el) => [...[...el.childNodes].filter((node) => node.nodeType === 3).map((node) => node.data), el.title, el.ariaLabel, el.label].filter((text) => typeof text === "string"));
  const leaks = () => {
    for (const details of document.querySelectorAll(".page details")) details.open = true;
    return pageText().filter((text) => spoilersIn(text).some(isHidden));
  };
  const readAll = (what) => {
    for (const page of ["run", "beads", "gourds", "tools", "skills", "materials", "bosses", "achievements", "endings"]) {
      open(page);
      const [leak] = leaks();
      expect(`${what}, ${page} shows: ${leak}`, !leak);
    }
    open("farming");
    for (const button of farmItems.querySelectorAll("button")) {
      button.click();
      for (const { value } of [...farmSelect.options]) {
        farmSelect.value = value;
        farmSelect.dispatchEvent(new Event("change"));
        const [leak] = leaks();
        expect(`${what}, farming ${value} shows: ${leak}`, !leak);
      }
    }
  };
  const hiddenOn = (page) => { open(page); return document.querySelectorAll(`[data-page="${page}"] .spoiler:not([hidden])`).length; };
  const names = new Set([...report.prayer_beads, ...report.gourd_seeds, ...report.playthrough.bosses, ...farming.routes.map(({ area }) => ({ region: area }))].map(({ region }) => region));
  for (const name of names) expect(`${name} isn't a known area`, !areaKey(name).startsWith("text:"));
  expect("the areas don't match", report.areas.every(({ id, name }) => areaKey(name) === `area:${id}`));
  const bosses = [...saved.bosses.required, ...saved.bosses.hidden];
  for (const { id, name } of bosses) expect(`${name} isn't recognized`, spoilersIn(name).includes(`boss:${id}`));
  for (const { id, name } of endings) expect(`${name} isn't recognized`, spoilersIn(name).includes(`ending:${id}`));

  expect("something is hidden while it's off", ["run", "beads", "bosses", "endings"].every((page) => !hiddenOn(page)));
  applySetting.hideSpoilers("on");
  readAll("nothing reached");
  expect("a hidden boss can be searched", !findItems("Genichiro").length && !findItems("Fountainhead").length);
  open("bosses");
  const totals = document.querySelector('[data-page="bosses"] .stat-value').textContent;
  document.querySelector('#boss-cards [data-spoiler="boss:genichiro"]').click();
  expect("a click doesn't show the boss", document.querySelectorAll("#boss-cards h3")[2].textContent === "Genichiro Ashina");
  for (const when of ["", " after a refresh", " after two refreshes"]) {
    expect(`the focus is lost${when}`, document.activeElement.dataset.shown === "boss:genichiro" && document.activeElement.checkVisibility());
    renderAll();
  }
  expect("a click shows more than one boss", document.querySelectorAll("#boss-cards h3 .spoiler").length === saved.bosses.required.length - 1);
  expect("a shown boss can't be searched", findItems("Genichiro").length === 1);
  expect("the total changed", document.querySelector('[data-page="bosses"] .stat-value').textContent === totals);
  open("endings");
  expect("the endings aren't numbered", document.querySelector("#endings .spoiler").textContent === "Ending 1" && !document.querySelector("#endings li"));
  const tip = document.querySelector('[data-page="beads"] .spoiler');
  open("beads");
  tip.click();
  expect("a shown tip isn't open", document.getElementById("tip-beads").checkVisibility() && document.getElementById("tip-beads").parentElement.open);

  report.areas.find(({ id }) => id === "castle").found = 1;
  report.playthrough.bosses.find(({ id }) => id === "gyoubu").status = "beaten";
  lastData = saved;
  renderAll();
  readAll("the castle reached");
  open("run");
  expect("a beaten boss is hidden", document.getElementById("run-list").textContent.includes("Gyoubu"));
  expect("a reached area is hidden", document.getElementById("area-castle"));
  expect("an area not reached shows", !document.getElementById("area-fountainhead"));
  Object.values(saved.slots)[0].stats.ng_plus = 1;
  renderAll();
  expect("New Game+ still hides bosses and areas", !document.querySelector('[data-spoiler^="boss:"], [data-spoiler^="area:"]'));
  expect("New Game+ shows the endings", hiddenOn("endings") === endings.length);

  lastData = data;
  renderAll();
  for (const [page, selector] of [["bosses", "h3 [data-spoiler^='boss:']"], ["endings", "h3 [data-spoiler^='ending:']"]]) {
    open(page);
    for (let next; (next = document.querySelector(`[data-page="${page}"] ${selector}`));) {
      if (page === "endings") expect("an ending doesn't say its steps name things", next.title.endsWith("Its steps name bosses and areas."));
      next.click();
      renderAll();
      expect(`${next.dataset.spoiler} loses the focus`, document.activeElement.dataset.shown === next.dataset.spoiler);
    }
  }
  readAll("every boss and ending shown");
  expect("a shown boss can't be searched without its area", findItems("Divine Dragon").length === 1 && !findItems("Divine Dragon")[0].place);
  expect("a shown boss gives away its area in search", !findItems("Fountainhead").length);
  open("bosses");
  const warnings = [...document.querySelectorAll('#boss-cards .warning .spoiler')];
  expect("a hidden warning looks like a tip", warnings.length && warnings.every((el) => el.textContent === "Hidden warning" && el.title.startsWith("You could miss something.")));
  open("beads");
  expect("a page warning looks like a tip", document.querySelector('[data-page="tools"] .spoiler.warning')?.textContent === "Hidden warning");
  open("bosses");
  document.querySelector("#boss-cards [data-spoiler='area:fountainhead']")?.click();
  expect("a shown area can't be searched", findItems("Fountainhead").length > 1);

  applySetting.hideSpoilers(undefined);
  farmItem = startItem;
  open(start);
  renderAll();
  return JSON.stringify(problems);
})()"""

PICK_ITEM = 'location.hash = "#/farming"; showPage(); document.getElementById("farm-sen").click(); null'

CHECK_ITEM = """(() => {
  const heading = document.getElementById("material-%(key)s");
  const row = heading?.closest("li");
  const box = heading?.getBoundingClientRect();
  const areas = [...(row?.querySelectorAll(".area") ?? [])];
  const text = row?.querySelector(".held-head p");
  return JSON.stringify(Object.entries({
    "Materials didn't open": openPage === "materials" && location.hash === "#/materials/%(key)s",
    "the item isn't shown": heading?.checkVisibility() && box.top >= topbar.offsetHeight && box.bottom <= innerHeight,
    "the item isn't focused": heading && document.activeElement === heading,
    "its places or directions aren't shown": "%(key)s" === "lapis-lazuli"
      ? areas.length && areas.every((area) => area.open && [...area.querySelectorAll("li")].some((li) => li.checkVisibility()))
      : text?.checkVisibility() && text.textContent.trim(),
  }).filter(([, ok]) => !ok).map(([what]) => what));
})()"""

CHECK_COMPACT = """(() => {
  const problems = [];
  const start = openPage;
  const textSize = root.dataset.textSize;
  const measure = (size) => pages.map(({ dataset: { page } }) => {
    location.hash = `#/${page}`;
    showPage();
    const small = [...document.querySelectorAll(".page :is(.checklist li, .ending li, .switch-row, .tab, .farm-pick button), .sidebar a")]
      .filter((el) => el.checkVisibility() && el.getBoundingClientRect().height < 24);
    if (small.length) problems.push(`compact ${page}: too small to click at ${size}%: ${small[0].textContent}`);
    return [page, root.scrollHeight];
  });
  for (const size of ["100", "90"]) {
    root.dataset.textSize = size;
    const normal = new Map(measure(size));
    root.dataset.compact = "on";
    for (const [page, height] of measure(size)) {
      if (height > normal.get(page) || (page === "beads" && height === normal.get(page))) problems.push(`compact ${page}: it isn't shorter at ${size}%`);
    }
    delete root.dataset.compact;
  }
  if (textSize) root.dataset.textSize = textSize; else delete root.dataset.textSize;
  location.hash = `#/${start}`;
  showPage();
  return JSON.stringify(problems);
})()"""

CHECK_BACK = """JSON.stringify(Object.entries({
  "Back didn't return to Farming": openPage === "farming" && location.hash === "#/farming",
  "Back lost the picked item": farmItem === "sen" && document.getElementById("farm-title").textContent === "Sen"
    && document.getElementById("farm-sen").getAttribute("aria-pressed") === "true"
    && document.querySelectorAll('#farm-items [aria-pressed="true"]').length === 1,
}).filter(([, ok]) => !ok).map(([what]) => what))"""

CHECK_ORDER = """(() => {
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(`page order: ${what}`); };
  const sent = [];
  const realPost = post;
  post = (_url, body) => { sent.push(body.pageOrder); return Promise.resolve({ ok: true }); };
  const links = () => [...sidebar.querySelectorAll("li a")].map((a) => a.hash.slice(2)).join();
  const rows = () => [...pageList.children].map((row) => row.dataset.pageRow).join();
  const move = (name, step) => pageRow(name).querySelector(`[data-step="${step}"]`);
  const normal = [...normalOrder, "settings"].join();
  const before = openPage;
  location.hash = "#/settings";
  showPage();
  move("run", 1).focus();
  move("run", 1).click();
  expect("the page didn't move", links().startsWith("beads,run,gourds") && links() === `${rows()},settings`);
  expect("focus was lost", document.activeElement === move("run", 1));
  expect("the move isn't announced", orderStatus.textContent === "This Run is now 2 of 10.");
  move("beads", -1).click();
  expect("the first page moves up", sent.length === 1 && move("beads", -1).ariaDisabled === "true");
  history.replaceState(null, "", location.pathname);
  showPage();
  expect("This Run isn't the home page", openPage === "run");
  normalOrderButton.click();
  expect("the normal order didn't come back", links() === normal && rows() === normalOrder.join() && sent[1].length === 0);
  showOrder(["endings", "nonsense", "run", "endings", "settings"]);
  expect("a damaged order breaks the sidebar", links() === `endings,${normal.replace(",endings", "")}`);
  showOrder();
  post = realPost;
  location.hash = `#/${before}`;
  showPage();
  return JSON.stringify(problems);
})()"""

CHECK_OPEN_ON = """(() => {
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(`open on: ${what}`); };
  const sent = [];
  const realPost = post;
  post = (_url, body) => { sent.push(body.lastPage); return Promise.resolve({ ok: true }); };
  const start = (changes) => {
    for (const key of ["openOn", "lastPage", "hiddenSections"]) delete root.dataset[key];
    Object.assign(root.dataset, changes);
    history.replaceState(null, "", location.pathname);
    openPage = null;
    showPage();
    return openPage;
  };
  expect("it doesn't start on This Run", start({ lastPage: "beads" }) === "run");
  expect("it saves the page when that's off", sent.length === 0);
  expect("the last page doesn't open", start({ openOn: "last", lastPage: "beads" }) === "beads" && location.hash === "#/beads");
  expect("the first start isn't This Run", start({ openOn: "last" }) === "run");
  expect("a hidden last page opens", start({ openOn: "last", lastPage: "beads", hiddenSections: "run beads" }) === "gourds");
  start({ openOn: "last", lastPage: "run" });
  sent.length = 0;
  for (const page of ["tools", "settings", "tools"]) { location.hash = `#/${page}`; showPage(); }
  expect("the page isn't saved once, without Settings", sent.join() === "tools");
  start({});
  post = realPost;
  return JSON.stringify(problems);
})()"""

ACCOUNT = "76561197960265729"

ENDING = """
  const block = (id) => document.getElementById(`video-guide:${id}`).closest(".ending");
  const boxes = (id) => [...block(id).querySelectorAll("input")];
  const isManual = (id) => !block(id).matches(".locked") && !block(id).querySelector(".locked-note") && boxes(id).every((box) => !box.disabled && !box.ariaDisabled);
  const locks = (id) => ({
    [`${id}: it isn't completed`]: block(id).querySelector(".count").textContent === "Complete",
    [`${id}: the steps aren't all ticked and locked`]: boxes(id).every((box) => box.checked && box.ariaDisabled === "true" && box.checkVisibility()),
    [`${id}: it doesn't say why`]: block(id).querySelector(".locked-note")?.checkVisibility() && boxes(id).every((box) => box.getAttribute("aria-describedby") === block(id).querySelector(".locked-note").id),
  });
  const total = () => document.querySelector('[data-page="endings"] .stat-value').textContent.trim();
  const failed = (checks) => JSON.stringify(Object.entries(checks).filter(([, ok]) => !ok).map(([what]) => what));
"""

TICK_ONE = "(() => {" + ENDING + """
  location.hash = "#/endings"; showPage();
  const manual = endings.every(({ id }) => isManual(id));
  boxes("purification")[0].click();
  window.postsBefore = postsStarted;
  return failed({ "an ending is locked without Steam": manual });
})()"""

CLICK_LOCKED = "(() => {" + ENDING + """
  const stayTicked = (click) => { boxes("purification").forEach(click); return boxes("purification").every((box) => box.checked); };
  return failed({
    "a locked step can be unticked": stayTicked((box) => box.click()),
    "a locked step can be unticked by its text": stayTicked((box) => box.nextElementSibling.click()),
  });
})()"""

CHECK_LOCKED = "(() => {" + ENDING + """
  return failed({
    ...locks("purification"),
    "a click on a locked step was sent": postsStarted === postsBefore,
    "another ending is locked too": ["return", "immortal_severance", "shura"].every(isManual),
    "the total is wrong": total().startsWith("1 / 4"),
  });
})()"""

TICK_AS_IT_UNLOCKS = "(() => {" + ENDING + """
  window.lastBox = boxes("shura")[1];
  lastBox.focus();
  lastBox.click();
  return failed({});
})()"""

CHECK_UNLOCKED_EDIT = "(() => {" + ENDING + """
  return failed({
    ...locks("shura"),
    "the edit showed an error": !noticeEl.textContent,
    "the focus was lost": document.activeElement.id === lastBox.id,
    "the total is wrong": total().startsWith("2 / 4"),
  });
})()"""

CHECK_PICKUPS = """(() => {
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(`new items: ${what}`); };
  const shown = () => pickupEl.textContent;
  const real = lastData;
  const realSlot = selectedSlot;
  const ids = ["first", "second"];
  const state = (count, { ng = 0, ...changes } = {}) => {
    const slots = {};
    const characters = {};
    for (const id of ids) {
      slots[id] = structuredClone(real.slots[realSlot]);
      characters[id] = { ...structuredClone(real.characters[realSlot]), id: `test ${id} %(width)s` };
      slots[id].stats.ng_plus = ng;
      slots[id].report.prayer_beads.forEach((bead, i) => { bead.collected = i < count; });
    }
    return { ...real, can_edit: true, slots, characters, ...changes };
  };
  const found = (count, changes) => { applyState({ ok: true, body: state(count, changes) }); return shown(); };
  const choose = (id) => { selectedSlot = id; renderAll(); };
  const quiet = (what, count, changes) => expect(what, found(count, changes) === "");
  const next = (count, changes) => expect(`${count} beads aren't announced`, found(count, changes) === `Prayer Bead found, ${count} of 40.`);
  selectedSlot = "first";
  resetPickups();
  quiet("a message on the first read", 3);
  quiet("a message when nothing changed", 3);
  next(4);
  expect("the message can't be seen", pickupEl.checkVisibility());
  expect("a second find loses the first", found(5) === "Prayer Bead found, 5 of 40. And 1 more.");
  expect("the first find is read out again", pickupNews.textContent === "Prayer Bead found, 5 of 40.");
  choose("second");
  expect("the message stays after switching characters", shown() === "" && pickupNews.textContent === "");
  choose("first");
  quiet("switching away and back keeps the old start", 7);
  next(8);
  clearPickup();
  quiet("an older save says something", 6);
  quiet("going back to the newer save repeats a find", 8);
  next(9);
  quiet("New Game+ says something", 2, { ng: 1 });
  next(3, { ng: 1 });
  quiet("a missing save says something", 4, { ng: 1, can_edit: false });
  quiet("a save that is back says something", 5, { ng: 1 });
  next(6, { ng: 1 });
  applyState(null);
  expect("the message stays after a failed refresh", shown() === "");
  quiet("a message right after a failed refresh", 7, { ng: 1 });
  applyState({ ok: false, body: {} });
  quiet("a message right after an error", 8, { ng: 1 });
  next(9, { ng: 1 });
  choosingSave = true;
  quiet("a message while choosing a save", 10, { ng: 1 });
  choosingSave = false;
  quiet("a message after choosing a save", 11, { ng: 1 });
  root.dataset.pickupMessage = "off";
  quiet("a message when it's turned off", 12, { ng: 1 });
  delete root.dataset.pickupMessage;

  for (const size of ["100", "130"]) {
    applySetting.textSize(size);
    resetPickups();
    const beads = (count) => state(count, { ng: Number(size) });
    const many = beads(3);
    applyState({ ok: true, body: beads(1) });
    const height = topbar.getBoundingClientRect().height;
    many.slots.first.report.gourd_seeds.forEach((seed) => { seed.collected = true; });
    many.slots.first.report.playthrough.bosses.forEach((boss) => { boss.status = "beaten"; });
    applyState({ ok: true, body: many });
    const [box, bar] = [pickupEl, topbar].map((el) => el.getBoundingClientRect());
    expect(`no message at ${size}%%`, shown().includes(" more."));
    expect(`the message leaves the header at ${size}%%`, box.top >= bar.top && box.bottom <= bar.bottom && box.right <= innerWidth && box.left >= sidebarToggle.getBoundingClientRect().right);
    expect(`the message moves the page at ${size}%%`, bar.height === height);
    expect(`the message is cut off at ${size}%%`, pickupEl.scrollHeight <= pickupEl.clientHeight + 1);
  }
  applySetting.textSize("100");
  const ready = [...document.querySelectorAll("iframe, [data-src]")].map((el) => el.src || el.dataset.src);
  expect("a video starts by itself", !ready.some((src) => /autoplay=1/.test(src)));
  selectedSlot = realSlot;
  lastData = real;
  resetPickups();
  renderAll();
  return JSON.stringify(problems);
})()"""

BREAK_SOUND = """(() => {
  const real = window.AudioContext;
  window.soundErrors = [];
  addEventListener("unhandledrejection", (event) => soundErrors.push(String(event.reason)));
  const fail = () => Promise.reject(new Error("no sound"));
  const quiet = () => Promise.resolve();
  const stop = () => { throw new Error("no sound"); };
  const kinds = [
    stop,
    function () { return { state: "suspended", resume: fail, close: fail }; },
    function () { return { state: "suspended", resume: quiet, close: stop }; },
    function () { return { state: "running", resume: quiet, close: fail, createGain: stop }; },
    function () { return { state: "running", resume: stop, close: quiet }; },
  ];
  const tries = kinds.map((kind) => { window.AudioContext = kind; return playPickupSound(); });
  window.AudioContext = undefined;
  tries.push(playPickupSound());
  window.AudioContext = real;
  Promise.allSettled(tries).then((done) => setTimeout(() => {
    window.soundDone = done.filter(({ status }) => status === "rejected").length + soundErrors.length;
  }, 100));
})()"""

START_SOUND = "window.testSound = new AudioContext(); null"

OPEN_LICENSES = 'location.hash = "#/settings"; showPage(); document.getElementById("licenses").click(); null'


def synthetic_save() -> bytes:
    data = bytearray(0xA00484 + 10)
    data[:4] = b"BND4"
    data[0x48:0x50] = (0x100010).to_bytes(8, "little")
    data[0xA00484] = 1
    return bytes(data)


def wait_until(ready) -> None:
    deadline = time.monotonic() + 20
    while not ready() and time.monotonic() < deadline:
        time.sleep(0.1)


CHECK_FINDER = """(() => {
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(`search: ${what}`); };
  const press = (key) => findInput.dispatchEvent(new KeyboardEvent("keydown", { key, bubbles: true, cancelable: true }));
  const names = () => found.map((item) => item.name);
  const start = (text) => {
    location.hash = "#/run";
    showPage();
    findOpen.click();
    findInput.value = text;
    findInput.dispatchEvent(new Event("input"));
  };
  const home = lastData;
  lastData = structuredClone(home);
  for (const bead of lastData.slots[selectedSlot].report.prayer_beads) bead.collected = true;
  for (const { skills } of lastData.slots[selectedSlot].report.skills) for (const skill of skills) skill.collected = false;
  setData("hideCollected", "on");
  renderAll();

  start("");
  expect("results show before typing", !findResults.checkVisibility());
  press("Escape");
  expect("Esc leaves the box open", !findBox.checkVisibility() && document.activeElement === findOpen);

  for (const [text, page, id] of [
    ["ORIN water", "beads", "item-beads:Ashina Depths:O'Rin of the Water"],
    ["glowing", "gourds", "item-gourds-list:Glowing Tree in the Middle of Mibu Village"],
    ["dilapidated", "run", "item-idol:11100000"],
    ["lady butterfly", "bosses", "item-bosses:Lady Butterfly"],
    ["ichimonji double", "skills", "item-skills:Ichimonji: Double"],
  ]) {
    start(text);
    const at = found.findIndex((item) => item.id === id);
    expect(`${text} isn't found`, at >= 0);
    for (let i = 0; i < at; i++) press("ArrowDown");
    press("Enter");
    for (const moment of ["at once", "after a refresh"]) {
      const target = document.getElementById(id);
      expect(`${text} isn't shown ${moment}`, openPage === page && target?.checkVisibility() && target.matches(".here"));
      expect(`${text} isn't focused ${moment}`, document.activeElement === target);
      renderAll();
    }
    expect(`${text} leaves the box open`, findBox.hidden);
  }
  start("beads-of-nothing");
  expect("no result isn't explained", findResults.textContent === "Nothing found");
  press("Enter");
  expect("Enter on no result leaves the page", openPage === "run" && !findBox.hidden);
  press("Escape");

  const missing = findable().filter((item) => !document.getElementById(item.id)).map((item) => item.id);
  expect(`no row for ${missing}`, !missing.length);
  expect("items are missing", findable().length > 110);
  expect("it tells the story choice", !/choice|cut off/i.test(JSON.stringify(findable())));
  showSections(["beads"]);
  start("water");
  expect("a hidden page is searched", !names().includes("O'Rin of the Water"));
  press("Escape");
  showSections();
  setData("hideCollected");
  lastData = home;
  renderAll();
  return JSON.stringify(problems);
})()"""

CHECK_SKILLS = """(() => {
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(`skills: ${what}`); };
  const trees = structuredClone(lastData.slots[selectedSlot].report.skills);
  const all = trees.flatMap((tree) => tree.skills);
  const learn = (count) => all.forEach((skill, i) => { skill.collected = count === null ? null : i < count; });
  const note = (count, unspent) => { learn(count); renderSkills(trees, unspent); return document.getElementById("skills-note").textContent; };
  const rows = () => [...document.querySelectorAll("#skills-list > li")];
  const total = () => document.querySelector('[data-page="skills"] .stat-value').textContent.replace(/\\s+/g, " ").trim();
  location.hash = "#/skills";
  showPage();
  expect("unspent points aren't taken off", note(0, 3) === "3 unspent points. 122 more needed for the rest." && total().startsWith("0 / 42"));
  expect("one point reads wrong", note(0, 1) === "1 unspent point. 124 more needed for the rest.");
  expect("extra points go below zero", note(41, 9) === "9 unspent points. That's enough for the rest.");
  expect("a finished list asks for more", note(42, 2) === "2 unspent points." && total().startsWith("42 / 42"));
  setData("hideCollected", "on");
  note(13, 0);
  expect("a tree that was just finished is hidden", rows()[0].checkVisibility());
  slotHistory = newHistory();
  note(13, 0);
  expect("a finished tree isn't hidden", !rows()[0].checkVisibility() && rows()[1].checkVisibility());
  slotHistory = newHistory();
  note(42, 0);
  expect("nothing says everything is hidden", document.querySelector("#skills-list + .hidden-note").checkVisibility());
  setData("hideCollected");
  expect("unreadable skills look missing", note(null, null) === "Your skills can't be read from this save." && !rows().length && total().startsWith("–"));
  historyBySlot[characterIn(selectedSlot)?.id ?? selectedSlot] = newHistory();
  renderAll();
  return JSON.stringify(problems);
})()"""

CHECK_RUN_NUMBERS = """JSON.stringify([
  runStats({ play_time: 0, sen: 0, skill_points: 0 }),
  runStats({ play_time: 137099, sen: 1234567, skill_points: 5 }),
  runStats({ skill_points: null }),
].map((html) => [...html.matchAll(/<dd>(.*?)<\\/dd>/g)].map((found) => found[1])))"""


CHECK_FINDER_LIST = """((size) => {
  const problems = [];
  const expect = (what, ok) => { if (!ok) problems.push(`search at ${size}%%: ${what}`); };
  const press = (key) => findInput.dispatchEvent(new KeyboardEvent("keydown", { key, bubbles: true, cancelable: true }));
  const option = () => findResults.querySelector('[aria-selected="true"]');
  const inView = () => {
    const [item, list, box, bar] = [option(), findResults, findBox, topbar].map((el) => el.getBoundingClientRect());
    return item.top >= list.top - 1 && item.bottom <= list.bottom + 1 && list.bottom <= innerHeight && box.top >= bar.bottom;
  };
  const beads = () => lastData.slots[selectedSlot].report.prayer_beads;
  const home = lastData;
  lastData = structuredClone(home);
  applySetting.textSize(size);
  location.hash = "#/run";
  showPage();
  scrollTo(0, 0);
  findOpen.focus();
  findOpen.click();
  expect("opening it with the keyboard closes it again", !findBox.hidden && document.activeElement === findInput);
  findInput.value = "ashina";
  findInput.dispatchEvent(new Event("input"));
  const steps = 14;
  let lost = 0;
  const places = new Set();
  for (let i = 0; i < steps; i++) { press("ArrowDown"); lost += !inView(); places.add(scrollY); }
  expect(`${lost} steps put the result or the box out of sight`, !lost);
  expect("the arrows scroll the page", places.size === 1);
  const [node, at, id] = [option(), findResults.scrollTop, found[foundAt].id];
  renderAll();
  expect("a refresh rebuilds the list", option() === node && findResults.scrollTop === at && at > 0);

  const first = beads().find((bead) => found[0].id.endsWith(`:${bead.name}`));
  first.collected = !first.collected;
  renderAll();
  expect("a changed label loses the selection", found[foundAt].id === id && option().id === `find-${steps}` && inView());
  lastData.slots[selectedSlot].report.prayer_beads = beads().filter((bead) => bead !== first);
  renderAll();
  expect("a shorter list loses the selection", found[foundAt].id === id && option().id === `find-${steps - 1}` && inView());
  for (const kind of ["required", "hidden"]) lastData.bosses[kind] = lastData.bosses[kind].filter((boss) => id !== `item-bosses:${boss.name}`);
  expect("the test didn't remove the selected result", !findable().some((item) => item.id === id));
  renderAll();
  press("Enter");
  expect("another result is picked when the selected one is gone",
    found.length && !option() && !findInput.hasAttribute("aria-activedescendant") && !findBox.hidden && openPage === "run");
  press("ArrowUp");
  expect("the arrows don't start again from the end", foundAt === found.length - 1 && inView());
  press("Escape");
  lastData = home;
  applySetting.textSize("100");
  renderAll();
  return JSON.stringify(problems);
})("%s")"""


SEARCH_BEFORE_RESIZE = """(() => {
  applySetting.textSize("%s");
  location.hash = "#/run";
  showPage();
  scrollTo(0, 0);
  findOpen.click();
  findInput.value = "ashina";
  findInput.dispatchEvent(new Event("input"));
  for (let i = 0; i < 14; i++) findInput.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowDown", bubbles: true, cancelable: true }));
  return null;
})()"""

SEARCH_AFTER_RESIZE = """(() => {
  const option = findResults.querySelector('[aria-selected="true"]');
  const [item, list, box, bar] = [option, findResults, findBox, topbar].map((el) => el.getBoundingClientRect());
  return option.id === "find-14" && item.top >= list.top - 1 && item.bottom <= list.bottom + 1 && list.bottom <= innerHeight && box.top >= bar.bottom;
})()"""


def check_finder_resize(window: webview.Window, size: str) -> list[str]:
    window.resize(480, 700)
    wait_until(lambda: window.evaluate_js("innerWidth <= 480 && innerHeight > 500"))
    window.evaluate_js(SEARCH_BEFORE_RESIZE % size)
    window.resize(480, 400)
    wait_until(lambda: window.evaluate_js("innerHeight <= 400"))
    wait_until(lambda: window.evaluate_js(SEARCH_AFTER_RESIZE))
    fits = window.evaluate_js(SEARCH_AFTER_RESIZE)
    window.evaluate_js('openFinder(false); applySetting.textSize("100"); null')
    return [] if fits else [f"search at {size}%: a smaller window puts the result or the box out of sight"]


def check_finder_list(window: webview.Window) -> list[str]:
    problems = []
    for size in ("100", "130"):
        problems += check_finder_resize(window, size)
    for size in ("100", "130"):
        problems += json.loads(window.evaluate_js(CHECK_FINDER_LIST % size))
    window.resize(800, 600)
    wait_until(lambda: window.evaluate_js("innerWidth") > 700)
    return problems


def check_run_numbers(window: webview.Window) -> list[str]:
    shown = json.loads(window.evaluate_js(CHECK_RUN_NUMBERS))
    expected = [["0m", "0", "0"], ["38h 4m", "1,234,567", "5"], ["Unknown"] * 3]
    return [] if shown == expected else [f"this run's numbers: {shown}"]


def check_endings(window: webview.Window, steam: dict[str, bool], folder: Path) -> list[str]:
    save = folder / ACCOUNT / "S0000.sl2"
    save.parent.mkdir()
    save.write_bytes(synthetic_save())
    app_settings.save_path = lambda: save
    tracker.update_snapshot(save, None)
    wait_until(lambda: window.evaluate_js("Boolean(characterIn(selectedSlot)?.id)"))

    def settle(check: str) -> list[str]:
        left: list[str] = []

        def ready() -> bool:
            left[:] = json.loads(window.evaluate_js(check))
            return not left

        wait_until(ready)
        return left

    def ticks() -> dict[str, bool]:
        saved = json.loads((folder / "characters.json").read_text())
        return saved["accounts"][ACCOUNT]["slots"]["0"]["endings"]

    problems = json.loads(window.evaluate_js(TICK_ONE))
    wait_until(ticks)
    saved = ticks()
    steam["Purification"] = True
    problems += settle(CHECK_LOCKED)
    problems += json.loads(window.evaluate_js(CLICK_LOCKED))
    problems += json.loads(window.evaluate_js(CHECK_LOCKED))
    steam["fires during an edit"] = True
    window.evaluate_js(TICK_AS_IT_UNLOCKS)
    problems += settle(CHECK_UNLOCKED_EDIT)
    if "fires during an edit" in steam:
        problems.append("the edit never reached the tracker")
    if not saved or ticks() != saved:
        problems.append("the player's own ticks changed")
    return problems


def pick_in_windows_dialog(window: webview.Window, answer: str | None) -> None:
    user32 = ctypes.windll.user32
    user32.GetWindow.restype = user32.SendDlgItemMessageW.restype = ctypes.c_void_p
    owner = ctypes.c_void_p(window.native.Handle.ToInt64())
    dialogs: list[int] = []

    def opened() -> bool:
        found = user32.GetWindow(owner, 6)
        if found and found != owner.value and user32.IsWindowVisible(ctypes.c_void_p(found)):
            dialogs.append(found)
        return bool(dialogs)

    wait_until(opened)
    assert dialogs, "the file picker never opened"
    dialog = ctypes.c_void_p(dialogs[0])
    assert window.evaluate_js("1 + 1") == 2, "the page froze while the picker was open"
    time.sleep(1)
    if answer is not None:
        user32.SetDlgItemTextW(dialog, 0x47C, answer)
    user32.PostMessageW(dialog, 0x111, 1 if answer is not None else 2, None)


WINDOWS = hasattr(ctypes, "windll")


def keep_on_top(window: webview.Window, on: bool) -> None:
    if WINDOWS:
        from webview.platforms.winforms import Func, Type

        window.native.Invoke(Func[Type](lambda: setattr(window, "on_top", on)))
    else:
        window.on_top = on


def check_picker(window: webview.Window, folder: Path) -> list[str]:
    save = folder / "picked.sl2"
    save.write_bytes(synthetic_save())
    wrong = folder / "wrong.sl2"
    wrong.write_bytes(b"not a save")
    before = save.read_bytes()
    problems: list[str] = []
    asked: list[dict] = []
    answers: list[str | None] = []
    release = threading.Event()
    real = window.create_file_dialog

    def dialog(**options) -> tuple[str, ...] | None:
        asked.append(options)
        if WINDOWS:
            return real(**options)
        release.wait(20)
        return (answers[-1],) if answers[-1] else None

    def expect(what: str, check: str) -> None:
        wait_until(lambda: window.evaluate_js(f"Boolean({check})"))
        if not window.evaluate_js(f"Boolean({check})"):
            problems.append(f"save picker: {what}")

    def pick(button: str, answer: str | None) -> None:
        asked.clear()
        answers.append(answer)
        release.clear()
        window.evaluate_js(f"{button}.click(); {button}.click(); null")
        wait_until(lambda: asked)
        window.evaluate_js("post('/api/save-picker', {}); null")
        if WINDOWS:
            pick_in_windows_dialog(window, answer)
        else:
            time.sleep(0.5)
            release.set()
        expect("it never closed", "!choosingSave")
        if len(asked) != 1:
            problems.append(f"save picker: it opened {len(asked)} times")

    def chosen() -> str:
        return app_settings.load().get("savePath", "")

    window.create_file_dialog = dialog
    keep_on_top(window, True)
    message = "document.querySelector('[data-page=settings] .save-message').textContent"
    used = "document.getElementById('save-used').textContent"
    window.evaluate_js("location.hash = '#/settings'; showPage(); null")
    expect("the text box shows in the app", "chooseButton.checkVisibility() && !pathForm.checkVisibility()")
    pick("chooseButton", None)
    if chosen() or window.evaluate_js(message):
        problems.append("save picker: canceling changed something")
    pick("chooseButton", str(save))
    expect("a good save isn't used", f"{used} === 'Using the save you chose.' && {message}.startsWith('Saved.')")
    if not chosen() or not Path(chosen()).samefile(save) or save.read_bytes() != before:
        problems.append("save picker: the wrong save is in use, or it changed")
    kept = chosen()
    pick("chooseButton", str(wrong))
    expect("a wrong file isn't refused", f"{message}.endsWith('Nothing was changed.')")
    if chosen() != kept:
        problems.append("save picker: a wrong file replaced the save")
    window.evaluate_js("findButton.focus(); findButton.click(); null")
    expect("it can't go back to finding the save", "!findButton.checkVisibility() && document.activeElement === chooseButton")
    if chosen():
        problems.append("save picker: the chosen save is still in use")
    tracker.save_problem = app_settings.save_path(), "unreadable"
    expect("no warning", "saveProblemBox.checkVisibility()")
    pick("saveProblemBox.querySelector('button')", None)
    tracker.save_problem = None
    expect("the warning stayed", "!saveProblemBox.checkVisibility()")
    keep_on_top(window, False)
    window.create_file_dialog = real
    return problems


def check_backup(window: webview.Window, folder: Path) -> list[str]:
    place = folder / "backups"
    place.mkdir()
    path = place / "backup.json"
    problems: list[str] = []
    real = window.create_file_dialog
    windows_dialog = app_window.WINDOWS
    name = "Object.values(lastData?.characters ?? {})[0]?.name"
    message = "document.getElementById('backup-message')?.textContent"

    def dialog(**options) -> tuple[str, ...] | None:
        if options.get("dialog_type") == webview.FileDialog.SAVE:
            return (str(path),)
        return real(**options) if windows_dialog else (str(path),)

    def expect(what: str, check: str) -> None:
        wait_until(lambda: window.evaluate_js(f"Boolean({check})"))
        if not window.evaluate_js(f"Boolean({check})"):
            problems.append(f"backup: {what}")

    def rename(to: str) -> None:
        window.evaluate_js(f"""(() => {{
          const input = document.querySelector("#slot-names input");
          input.value = "{to}";
          input.dispatchEvent(new Event("change"));
        }})()""")
        expect(f"the name {to} wasn't saved", f"{name} === '{to}'")

    def press(button: str, answer: bool) -> None:
        window.evaluate_js(f"window.confirm = (text) => {{ window.asked = text; return {json.dumps(answer)}; }}; {button}.click(); null")

    window.create_file_dialog = dialog
    window.evaluate_js("location.hash = '#/settings'; showPage(); null")
    expect("the buttons are missing", "backUpButton.checkVisibility() && restoreButton.checkVisibility() && !undoButton.checkVisibility()")
    rename("Before")
    press("backUpButton", True)
    expect("no backup was made", f"{message} === 'Backed up.'")
    if not path.is_file():
        return [*problems, "backup: the file is missing"]
    rename("After")
    for answer in (False, True):
        window.evaluate_js("window.asked = null; null")
        press("restoreButton", answer)
        if windows_dialog:
            pick_in_windows_dialog(window, str(path))
        if not answer:
            expect("it doesn't ask first", "window.asked === 'Replace your names, ticks and settings?'")
            expect("saying no changes something", f"{name} === 'After' && !undoButton.checkVisibility()")
    expect("the restore didn't work", f"{message} === 'Restored.' && {name} === 'Before' && undoButton.checkVisibility()")
    expect("Undo restore doesn't have the focus after a restore", "document.activeElement === undoButton")
    press("undoButton", True)
    expect("the undo didn't work", f"{message} === 'The restore was undone.' && {name} === 'After' && !undoButton.checkVisibility()")
    expect("Restore doesn't have the focus after an undo", "document.activeElement === restoreButton")
    saved = json.loads(path.read_text())
    for account in saved["characters"]["accounts"].values():
        for character in account["slots"].values():
            character["id"] = "0" * 16
    path.write_text(json.dumps(saved))
    press("restoreButton", True)
    if windows_dialog:
        pick_in_windows_dialog(window, str(path))
    expect("it doesn't ask about another character",
           f"{message} === 'Restored.' && questionEl.textContent.includes('Before') && questionEl.textContent.includes('After')")
    window.evaluate_js("questionEl.querySelector('[data-answer=new]')?.click(); null")
    expect("New doesn't keep the slot's own name", f"{name} === 'After' && !questionEl.textContent")
    expect("the page isn't ready", "document.getElementById('area-castle') && endings.length && farming")
    rename("")
    server.backup._notice = server.backup.DAMAGED
    window.evaluate_js("poller.refresh(); null")
    expect("it doesn't say that a copy is damaged", "noticeEl.checkVisibility() && noticeEl.textContent.includes('its copy is damaged')")
    window.evaluate_js("noticeEl.querySelector('button')?.click(); poller.refresh(); null")
    expect("the message can't be dismissed", "!noticeEl.textContent")
    rename("Kept")
    files = {name: server.backup._content(path) for name, path in server.backup._paths(folder).items()}
    rename("Mixed")
    server.backup._held.pop(folder).close()
    copy = json.dumps({"files": files, "sha256": server.backup._checksum(files)})
    server.backup._write(folder / "restore_in_progress.json", copy)
    window.evaluate_js("poller.refresh(); null")
    expect("a restore that another copy left isn't put back", f"{message}.includes('your old data was put back') && {name} === 'Kept'")
    expect("the page isn't ready again", "document.getElementById('area-castle') && endings.length && farming")
    server.backup._held.pop(folder).close()
    (folder / "restore_in_progress.json").write_text("{}")
    window.evaluate_js("poller.refresh(); null")
    expect("a damaged copy doesn't reload the page", f"recovery === 2 && {message}.includes('its copy is damaged') && {name} === 'Kept'")
    expect("the page isn't ready after a damaged copy", "document.getElementById('area-castle') && endings.length && farming")
    press("backUpButton", True)
    expect("no backup can be made after the reload", f"{message} === 'Backed up.'")
    rename("")
    window.create_file_dialog = real
    return problems


def check_save_problems(window: webview.Window, folder: Path) -> list[str]:
    save = app_settings.save_path()
    shown = "saveProblemBox.checkVisibility() && saveProblemBox.textContent.includes(%s)"
    kept = " && document.querySelectorAll('#slot-tabs button').length === 1"
    problems: list[str] = []

    def expect(what: str, check: str) -> None:
        wait_until(lambda: window.evaluate_js(f"Boolean({check})"))
        if not window.evaluate_js(f"Boolean({check})"):
            problems.append(what)

    for kind, text in (("unreadable", "can't read your save"), ("missing", "is missing")):
        tracker.save_problem = save, kind
        expect(f"{kind}: no warning, or the progress is gone", shown % json.dumps(text) + kept)
        window.evaluate_js("showSaveInfo({ canPickSave: false }); saveProblemBox.querySelector('button').click(); null")
        expect(f"{kind}: the button didn't open the save location without an app window",
               "openPage === 'settings' && document.activeElement === pathInput")
        window.evaluate_js("loadSaveInfo(); null")
        tracker.save_problem = None
        expect(f"{kind}: the warning stayed", "!saveProblemBox.checkVisibility()" + kept)
    controls = "[...document.querySelectorAll('#slot-names input, #endings .ending:not(.locked) input')]"
    can_edit = controls + ".length > 1 && " + controls + ".every((el) => el.disabled === %s)"
    away = save.with_suffix(".away")
    window.evaluate_js("location.hash = '#/settings'; showPage(); null")
    save.rename(away)
    tracker.save_problem = save, "missing"
    expect("deleted save: no warning", shown % json.dumps("is missing") + kept)
    expect("deleted save: the controls still work", can_edit % "true")
    name = "document.querySelector('#slot-names input')"
    window.evaluate_js(f"{name}.value = 'Half typed'; {name}.dispatchEvent(new Event('change')); renderAll(); null")
    time.sleep(1)
    expect("deleted save: a typed name was lost or sent",
           f"{name}.value === 'Half typed' && document.getElementById('notice').textContent === ''"
           " && Object.values(lastData.characters)[0].name === ''")
    away.rename(save)
    tracker.save_problem = None
    expect("deleted save: the controls stayed off", can_edit % "false")
    expect("deleted save: the typed name wasn't saved afterwards",
           f"{name}.value === 'Half typed' && Object.values(lastData.characters)[0].name === 'Half typed'")
    app_settings.save_path = lambda: folder / "nothing here"
    expect("no save: the page doesn't say so", shown % json.dumps("No Sekiro save was found"))
    app_settings.save_path = lambda: save
    expect("no save: the message stayed", "!saveProblemBox.checkVisibility()" + kept)
    return problems


def check_item_links(window: webview.Window) -> list[str]:
    problems: list[str] = []

    def settle(key: str, check: str) -> None:
        left: list[str] = []

        def ready() -> bool:
            left[:] = json.loads(window.evaluate_js(check))
            return not left

        wait_until(ready)
        problems.extend(f"farming {key}: {problem}" for problem in left)

    for key in LINKED:
        window.evaluate_js(PICK_ITEM)
        window.evaluate_js(f'document.getElementById("farm-{key}").click(); null')
        settle(key, CHECK_ITEM % {"key": key})
        window.evaluate_js("history.back(); null")
        settle(key, CHECK_BACK)
    return problems


def is_on_top(window: webview.Window) -> bool:
    return window.native.TopMost if app_window.WINDOWS else window.native.level() > 0


def off_center(window: webview.Window) -> list[str]:
    from webview.platforms.winforms import WinForms

    bounds, area = window.native.Bounds, WinForms.Screen.PrimaryScreen.WorkingArea
    problems = []
    for side, start, size, area_start, area_size in (
        ("across", bounds.X, bounds.Width, area.X, area.Width),
        ("down", bounds.Y, bounds.Height, area.Y, area.Height),
    ):
        before, after = start - area_start, area_start + area_size - start - size
        if abs(before - after if size <= area_size else before) > 3:
            problems.append(f"not centered {side}: {before} before, {after} after")
    return problems


def reopen(folder: str, step: str) -> None:
    app_settings.SETTINGS_PATH = Path(folder) / "settings.json"
    app_settings.save_path = lambda: None
    create = webview.create_window
    webview.create_window = lambda *args, **options: create(*args, **options, hidden=True)
    httpd = make_server("127.0.0.1", 0, server.app, threaded=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    window = app_window.open_window(f"http://127.0.0.1:{httpd.server_port}")
    problems = ["the page never loaded"]

    def keep_on_top(choice: str) -> None:
        window.evaluate_js(f'saveSetting("keep on top", "keepOnTop", "{choice}"); null')
        wait_until(lambda: is_on_top(window) == (choice == "on"))
        if is_on_top(window) != (choice == "on"):
            problems.append(f"{step}: keep on top did not turn {choice}")

    def use_the_window() -> None:
        try:
            if not window.events.loaded.wait(60):
                return
            problems.clear()
            if is_on_top(window) != (step not in ("fresh", "first", "lost")):
                problems.append(f"{step}: keep on top started wrong")
            if app_window.WINDOWS and step in ("fresh", "lost"):
                problems.extend(f"{step}: {problem}" for problem in off_center(window))
            if step == "first":
                window.resize(900, 620)
                window.move(70, 60)
                for choice in ("on", "off", "on"):
                    keep_on_top(choice)
            if step == "maximize":
                window.maximize()
            if step == "minimize":
                window.minimize()
            time.sleep(1)
        finally:
            if not app_window.WINDOWS:
                window.events.closing.set()
            window.destroy()

    webview.start(use_the_window)
    httpd.shutdown()
    assert not problems, problems


def check_reopening() -> None:
    with tempfile.TemporaryDirectory() as folder:
        settings = Path(folder) / "settings.json"

        def run(step: str) -> dict:
            command = [sys.executable, "-m", "tools.test_window", folder, step]
            subprocess.run(command, check=True, timeout=120)
            return json.loads(settings.read_text())["window"]

        fresh = run("fresh")
        settings.unlink()
        first = run("first")
        assert (first["width"], first["height"], first["maximized"]) == (900, 620, False), first
        assert run("again") == first
        assert run("minimize") == first
        if app_window.WINDOWS:
            for step in ("maximize", "still maximized"):
                place = run(step)
                assert place == {**first, "maximized": True}, (step, place)
        settings.write_text(json.dumps({"window": {**first, "x": 90000}}))
        lost = run("lost")
        assert lost == fresh, (lost, fresh)


def main() -> None:
    opened: list[str] = []
    webbrowser.open = lambda url, *_: bool(opened.append(url)) or True
    problems = ["the page never loaded"]
    steam: dict[str, bool] = {}

    def read_steam(_id: int) -> dict[str, bool]:
        if request.method == "POST" and steam.pop("fires during an edit", False):
            steam["Shura"] = True
        return {name: value for name, value in steam.items() if name != "fires during an edit"}

    from SekiroApp import allow_sound

    allow_sound({"pickupSound": "on"})
    with tempfile.TemporaryDirectory() as folder:
        save = Path(folder) / "S0000.sl2"
        save.write_bytes(synthetic_save())
        server.STATE_PATH = tracker.OUTPUT_PATH = Path(folder) / "achievement_state.json"
        app_settings.SETTINGS_PATH = Path(folder) / "settings.json"
        app_settings.save_path = lambda: save
        server.read_achievements = read_steam
        tracker.update_snapshot(save, None)
        httpd = make_server("127.0.0.1", 0, server.app, threaded=True)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        window = webview.create_window("Test", f"http://127.0.0.1:{httpd.server_port}", hidden=True)
        assert window

        def use_the_page() -> None:
            nonlocal problems
            try:
                if window.events.loaded.wait(60):
                    window.evaluate_js('saveSetting("the theme", "theme", "dark"); null')
                    wait_until(app_settings.SETTINGS_PATH.exists)
                    ready = "Boolean(document.getElementById('area-castle') && endings.length && farming)"
                    wait_until(lambda: window.evaluate_js(ready))
                    problems = json.loads(window.evaluate_js(CHECK_LINKS))
                    wait_until(lambda: opened)
                    problems += json.loads(window.evaluate_js(CHECK_ORDER))
                    problems += json.loads(window.evaluate_js(CHECK_OPEN_ON))
                    problems += check_item_links(window)
                    problems += check_run_numbers(window)
                    problems += check_finder_list(window)
                    problems += json.loads(window.evaluate_js(CHECK_FINDER))
                    problems += json.loads(window.evaluate_js(CHECK_SKILLS))
                    problems += json.loads(window.evaluate_js(CHECK_SPOILERS))
                    problems += check_endings(window, steam, Path(folder))
                    problems += check_backup(window, Path(folder))
                    problems += check_picker(window, Path(folder))
                    for width in (480, 464):
                        window.resize(width, 400)
                        wait_until(lambda: window.evaluate_js("innerWidth") <= width)
                        problems += json.loads(window.evaluate_js(CHECK_PICKUPS % {"width": width}))
                    window.resize(800, 600)
                    window.evaluate_js(BREAK_SOUND)
                    wait_until(lambda: window.evaluate_js("window.soundDone !== undefined"))
                    if window.evaluate_js("window.soundDone") != 0:
                        problems.append("the new item sound throws an error")
                    window.evaluate_js(START_SOUND)
                    wait_until(lambda: window.evaluate_js("testSound.state === 'running'"))
                    if not window.evaluate_js("testSound.state === 'running'"):
                        problems.append("the new item sound needs a click first")
                    problems += check_save_problems(window, Path(folder))
                    problems += json.loads(window.evaluate_js(CHECK_COMPACT))
                    window.evaluate_js(OPEN_LICENSES)
                    wait_until(lambda: len(opened) > 1)
            finally:
                window.destroy()

        webview.start(use_the_page)
        httpd.shutdown()
        for file in server.backup._held.values():
            file.close()
        assert app_settings.load() == {"theme": "dark"}, "the app window can't save a change"
    assert not problems, problems
    assert len(opened) == 2, f"opened in the browser: {opened}"
    assert "gamepressure.com" in opened[0] and opened[1].endswith("/licenses.txt"), opened
    check_reopening()
    print("window ok")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        reopen(*sys.argv[1:])
    else:
        main()

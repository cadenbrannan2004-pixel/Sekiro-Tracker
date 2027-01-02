import json
import tempfile
import threading
import time
import webbrowser
from pathlib import Path

import webview
from flask import request
from werkzeug.serving import make_server

from sekiro_tracker import app_settings, server, tracker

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

OPEN_LICENSES = 'location.hash = "#/settings"; showPage(); document.getElementById("licenses").click(); null'


def synthetic_save() -> bytes:
    data = bytearray(0xA00484 + 10)
    data[0] = data[0xA00484] = 1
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
        window.evaluate_js("saveProblemBox.querySelector('a').click(); null")
        expect(f"{kind}: the link didn't open the save location",
               "openPage === 'settings' && document.activeElement === pathInput")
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


def main() -> None:
    opened: list[str] = []
    webbrowser.open = lambda url, *_: bool(opened.append(url)) or True
    problems = ["the page never loaded"]
    steam: dict[str, bool] = {}

    def read_steam(_id: int) -> dict[str, bool]:
        if request.method == "POST" and steam.pop("fires during an edit", False):
            steam["Shura"] = True
        return {name: value for name, value in steam.items() if name != "fires during an edit"}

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
                    problems += check_endings(window, steam, Path(folder))
                    problems += check_save_problems(window, Path(folder))
                    window.evaluate_js(OPEN_LICENSES)
                    wait_until(lambda: len(opened) > 1)
            finally:
                window.destroy()

        webview.start(use_the_page)
        httpd.shutdown()
        assert app_settings.load() == {"theme": "dark"}, "the app window can't save a change"
    assert not problems, problems
    assert len(opened) == 2, f"opened in the browser: {opened}"
    assert "gamepressure.com" in opened[0] and opened[1].endswith("/licenses.txt"), opened
    print("window ok")


if __name__ == "__main__":
    main()

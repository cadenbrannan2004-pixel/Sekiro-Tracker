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
    data[:4] = b"BND4"
    data[0x48:0x50] = (0x100010).to_bytes(8, "little")
    data[0xA00484] = 1
    return bytes(data)


def wait_until(ready) -> None:
    deadline = time.monotonic() + 20
    while not ready() and time.monotonic() < deadline:
        time.sleep(0.1)


CHECK_RUN_NUMBERS = """JSON.stringify([
  runStats({ play_time: 0, sen: 0, skill_points: 0 }),
  runStats({ play_time: 137099, sen: 1234567, skill_points: 5 }),
  runStats({ skill_points: null }),
].map((html) => [...html.matchAll(/<dd>(.*?)<\\/dd>/g)].map((found) => found[1])))"""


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
                    problems += json.loads(window.evaluate_js(CHECK_OPEN_ON))
                    problems += check_item_links(window)
                    problems += check_run_numbers(window)
                    problems += check_endings(window, steam, Path(folder))
                    problems += check_backup(window, Path(folder))
                    problems += check_picker(window, Path(folder))
                    problems += check_save_problems(window, Path(folder))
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

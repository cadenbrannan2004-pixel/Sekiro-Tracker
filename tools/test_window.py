import json
import tempfile
import threading
import time
import webbrowser
from pathlib import Path

import webview
from werkzeug.serving import make_server

from sekiro_tracker import app_settings, server, tracker

CHECK_LINKS = """(() => {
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
  for (const { key, kind } of farming.materials) {
    document.getElementById(`farm-${key}`).click();
    const routes = allRoutes(key);
    expect(`farming ${key}: no route and no reason`, routes.length ? kind !== "once" : shown(".no-route").length === 1);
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
        line.textContent === "Availability later in the game" && line.getAttribute("aria-label").startsWith(`${line.textContent}: `)));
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
  document.querySelector(`[id="pictures-page:beads"]`).click();
  return JSON.stringify(problems);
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


def main() -> None:
    opened: list[str] = []
    webbrowser.open = lambda url, *_: bool(opened.append(url)) or True
    problems = ["the page never loaded"]
    with tempfile.TemporaryDirectory() as folder:
        save = Path(folder) / "S0000.sl2"
        save.write_bytes(synthetic_save())
        server.STATE_PATH = tracker.OUTPUT_PATH = Path(folder) / "achievement_state.json"
        app_settings.SETTINGS_PATH = Path(folder) / "settings.json"
        app_settings.save_path = lambda: save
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

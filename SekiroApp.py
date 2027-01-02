
import os
import sys
import threading
from pathlib import Path

import webview
from werkzeug.serving import make_server

from sekiro_tracker import app_settings, app_window, server, tracker, updater

if getattr(sys, "frozen", False):
    data_dir = Path(os.environ.get("APPDATA") or Path.home()) / "SekiroTracker"
    data_dir.mkdir(parents=True, exist_ok=True)
    server.WEB_DIR = Path(sys._MEIPASS) / "web"
    server.STATE_PATH = tracker.OUTPUT_PATH = data_dir / "achievement_state.json"
    app_settings.SETTINGS_PATH = data_dir / "settings.json"


BROWSER_OPTIONS = "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"
SOUND_WITHOUT_CLICK = "--autoplay-policy=no-user-gesture-required"


def allow_sound(settings):
    if settings.get("pickupSound") == "on":
        os.environ.setdefault(BROWSER_OPTIONS, SOUND_WITHOUT_CLICK)
    elif os.environ.get(BROWSER_OPTIONS) == SOUND_WITHOUT_CLICK:
        del os.environ[BROWSER_OPTIONS]


def watch():
    try:
        tracker.run()
    except SystemExit as exc:
        print(exc)


def main():
    allow_sound(app_settings.load())
    threading.Thread(target=watch, daemon=True).start()

    httpd = make_server("127.0.0.1", 0, server.app, threaded=True)
    url = f"http://127.0.0.1:{httpd.server_port}"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    window = app_window.open_window(url)
    if updater.FROZEN:
        window.events.loaded += updater.remove_leftover
    webview.start(icon=str(server.WEB_DIR / "DeathKanji.ico"))
    httpd.shutdown()


if __name__ == "__main__":
    server.backup.owns(server.STATE_PATH.parent)
    main()

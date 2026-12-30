import tempfile
import threading
import time
from pathlib import Path

import webview
from werkzeug.serving import make_server

from sekiro_tracker import app_settings, server


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        server.STATE_PATH = Path(folder) / "achievement_state.json"
        app_settings.SETTINGS_PATH = Path(folder) / "settings.json"
        httpd = make_server("127.0.0.1", 0, server.app, threaded=True)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        window = webview.create_window("Test", f"http://127.0.0.1:{httpd.server_port}", hidden=True)
        assert window

        def save_from_the_page() -> None:
            try:
                if window.events.loaded.wait(60):
                    window.evaluate_js('saveSetting("the theme", "theme", "dark"); null')
                    deadline = time.monotonic() + 20
                    while not app_settings.SETTINGS_PATH.exists() and time.monotonic() < deadline:
                        time.sleep(0.1)
            finally:
                window.destroy()

        webview.start(save_from_the_page)
        httpd.shutdown()
        assert app_settings.load() == {"theme": "dark"}, "the app window can't save a change"
    print("window ok")


if __name__ == "__main__":
    main()

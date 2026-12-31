import ctypes
import tempfile
import threading
import time
import webbrowser
from pathlib import Path

import webview
from werkzeug.serving import make_server

from sekiro_tracker import app_settings, server

DOWNLOAD = "https://developer.microsoft.com/en-us/microsoft-edge/webview2/"
MODES = {"IE=edge": 11, "IE=7": 7, "IE=5": 5}


def wait_until(ready) -> bool:
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if ready():
            return True
        time.sleep(0.2)
    return False


def main() -> None:
    opened: list[str] = []
    webbrowser.open = lambda url, *_: bool(opened.append(url)) or True
    problems = ["the window never opened"]
    mode = next(iter(MODES))

    @server.app.after_request
    def use_mode(response):
        response.headers["X-UA-Compatible"] = mode
        response.headers["Cache-Control"] = "no-store"
        return response

    with tempfile.TemporaryDirectory() as folder:
        server.STATE_PATH = Path(folder) / "achievement_state.json"
        app_settings.SETTINGS_PATH = Path(folder) / "settings.json"
        httpd = make_server("127.0.0.1", 0, server.app, threaded=True)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{httpd.server_port}"
        window = webview.create_window("Test", url, background_color="#F2EFE8")
        assert window

        def use_the_page() -> None:
            nonlocal problems, mode
            try:
                if not window.events.shown.wait(60):
                    return
                from System import Func, Type
                from System.Reflection import BindingFlags
                from webview.platforms.winforms import BrowserView, renderer

                form = BrowserView.instances[window.uid]
                seen: dict = {}

                def read() -> None:
                    seen.clear()
                    page = form.webview.Document
                    if page is None or page.Body is None:
                        return
                    link = page.GetElementById("download")
                    dom = page.DomDocument
                    seen.update(
                        url=str(page.Url),
                        mode=dom.GetType().InvokeMember("documentMode", BindingFlags.GetProperty, None, dom, None),
                        text=str(page.Body.InnerText),
                        link=str(link.InnerText) if link and link.OffsetRectangle.Height > 0 else "",
                        visible=form.webview.Visible,
                        quiet=form.webview.ScriptErrorsSuppressed,
                    )

                def click() -> None:
                    form.webview.Document.GetElementById("download").InvokeMember("click")

                def shown() -> bool:
                    form.Invoke(Func[Type](read))
                    return bool(
                        seen
                        and seen["url"].endswith("/webview2.html")
                        and seen["mode"] == MODES[mode]
                        and "needs Microsoft's WebView2 Runtime" in seen["text"]
                        and "Your progress is safe." in seen["text"]
                        and seen["link"] == DOWNLOAD
                        and seen["visible"]
                        and seen["quiet"]
                    )

                problems = [] if renderer == "mshtml" else [f"the engine was {renderer}"]
                for mode in MODES:
                    window.load_url(url)
                    if not wait_until(shown):
                        problems.append(f"{mode}: no message: {seen}")
                        continue
                    time.sleep(2)
                    if not shown():
                        problems.append(f"{mode}: the message went away: {seen}")
                    if ctypes.windll.user32.FindWindowW("Internet Explorer_TridentDlgFrame", None):
                        problems.append(f"{mode}: an error pop-up opened")
                    opened.clear()
                    form.Invoke(Func[Type](click))
                    if not wait_until(lambda: opened) or opened != [DOWNLOAD]:
                        problems.append(f"{mode}: the link opened {opened}")
                    print(mode, seen, opened)
            except Exception as exc:
                problems = [repr(exc)]
            finally:
                window.destroy()

        webview.start(use_the_page, gui="mshtml")
        httpd.shutdown()
    assert not problems, problems
    print("old engine ok")


if __name__ == "__main__":
    main()

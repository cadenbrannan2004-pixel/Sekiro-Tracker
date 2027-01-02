import sys
import threading
from collections.abc import Callable
from pathlib import Path

import webview

from . import StateFileError, app_settings
from .save_reader import default_save_folder

FILE_TYPES = ("Sekiro saves (*.sl2)", "All files (*.*)")

_lock = threading.Lock()
_status = {"open": False, "saved": False, "error": ""}


def available() -> bool:
    return bool(webview.windows)


def status() -> dict:
    return _status


def start(work: Callable[[webview.Window], str | None] | None = None) -> dict:
    global _status
    with _lock:
        if not _status["open"]:
            _status = {"open": True, "saved": False, "error": ""}
            threading.Thread(target=_choose, args=(work or _choose_save,), daemon=True).start()
        return _status


class Canceled(Exception):
    pass


def _choose(work: Callable[[webview.Window], str | None]) -> None:
    global _status
    saved = False
    try:
        error = work(webview.windows[0])
        saved = not error
    except Canceled:
        error = None
    except StateFileError as exc:
        error = str(exc)
    except Exception as exc:
        print(f"Could not use the chosen file: {exc}")
        error = "The tracker couldn't open or save your choice"
    _status = {"open": False, "saved": saved, "error": error or ""}


def _choose_save(window: webview.Window) -> str | None:
    folder = default_save_folder()
    if folder is None or not folder.is_dir():
        folder = Path.home()
    path = ask(window, directory=str(folder), file_types=FILE_TYPES)
    return app_settings.update({"savePath": path})


def ask(window: webview.Window, **options) -> str:
    picked: list[str] = []

    def show() -> None:
        found = window.create_file_dialog(**options) or ()
        picked.extend([found] if isinstance(found, str) else found)

    if sys.platform == "win32":
        from webview.platforms.winforms import Func, Type

        window.native.Invoke(Func[Type](show))
    else:
        show()
    if not picked:
        raise Canceled
    return picked[0]

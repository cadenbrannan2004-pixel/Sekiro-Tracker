import sys
import threading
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


def start() -> dict:
    global _status
    with _lock:
        if not _status["open"]:
            _status = {"open": True, "saved": False, "error": ""}
            threading.Thread(target=_choose, daemon=True).start()
        return _status


def _choose() -> None:
    global _status
    path = None
    try:
        path = _ask(webview.windows[0])
        error = app_settings.update({"savePath": path}) if path else None
    except StateFileError as exc:
        error = str(exc)
    except Exception as exc:
        print(f"Could not choose a save: {exc}")
        error = "The tracker couldn't open or save your choice"
    _status = {"open": False, "saved": bool(path) and not error, "error": error or ""}


def _ask(window: webview.Window) -> str | None:
    folder = default_save_folder()
    if folder is None or not folder.is_dir():
        folder = Path.home()
    picked: list[str] = []

    def show() -> None:
        picked.extend(window.create_file_dialog(directory=str(folder), file_types=FILE_TYPES) or ())

    if sys.platform == "win32":
        from webview.platforms.winforms import Func, Type

        window.native.Invoke(Func[Type](show))
    else:
        show()
    return picked[0] if picked else None

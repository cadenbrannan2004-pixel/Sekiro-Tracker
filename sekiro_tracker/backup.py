import json
import os
from contextlib import suppress
from datetime import date
from pathlib import Path
from secrets import token_hex

import webview

from . import STATE_LOCK, StateFileError, account_materials, app_settings, characters, save_picker
from . import load_json, save_json
from .save_reader import NUM_SLOTS
from .steam_achievements import is_steam_id64

APP, FORMAT = "Sekiro Tracker", 1
UNDO_NAME = "before_restore.json"
FILE_TYPES = ("Sekiro Tracker backups (*.json)",)
MAX_BYTES, MAX_NUMBER, MAX_TEXT, MAX_NAME = 5_000_000, 10**9, 200, 32
SLOTS = {str(slot) for slot in range(NUM_SLOTS)}
UNCHANGED = "Nothing was changed"

_chosen: dict | None = None


def _paths(folder: Path) -> dict[str, Path]:
    names = (characters.FILE_NAME, account_materials.FILE_NAME, account_materials.COPY_NAME)
    return {name: folder / name for name in names} | {"settings.json": app_settings.SETTINGS_PATH}


def _documents() -> str:
    folder = Path.home() / "Documents"
    return str(folder if folder.is_dir() else Path.home())


def collect(folder: Path) -> dict:
    with STATE_LOCK:
        settings = load_json(app_settings.SETTINGS_PATH, {})
        return {
            "app": APP,
            "format": FORMAT,
            "characters": characters.to_back_up(folder),
            "totals": account_materials.to_back_up(folder),
            "settings": app_settings.valid_values(settings),
        }


def back_up(folder: Path, window: webview.Window) -> str | None:
    collect(folder)
    picked = save_picker.ask(
        window,
        dialog_type=webview.FileDialog.SAVE,
        directory=_documents(),
        save_filename=f"Sekiro Tracker backup {date.today()}.json",
        file_types=FILE_TYPES,
    )
    return write(folder, Path(picked), collect(folder))


def write(folder: Path, path: Path, data: dict) -> str | None:
    if path.suffix.lower() != ".json":
        path = path.with_name(f"{path.name}.json")
        if path.exists():
            return f"{path.name} already exists. Choose another name"
    if path.parent.resolve() in {file.parent.resolve() for file in _paths(folder).values()}:
        return "The tracker keeps its own files in that folder. Choose another one"
    tmp = path.with_name(f"{path.name}.{token_hex(4)}.tmp")
    try:
        with open(tmp, "x") as file:
            json.dump(data, file, indent=2)
        os.replace(tmp, path)
    except OSError:
        return "The backup couldn't be saved there. Choose another folder"
    finally:
        with suppress(OSError):
            tmp.unlink(missing_ok=True)
    return None


def choose(window: webview.Window) -> str | None:
    global _chosen
    _chosen = None
    picked = save_picker.ask(window, directory=_documents(), file_types=FILE_TYPES)
    _chosen = read(Path(picked))
    return None


def read(path: Path) -> dict:
    try:
        with open(path, "rb") as file:
            content = file.read(MAX_BYTES + 1)
    except OSError as exc:
        raise StateFileError(f"That file can't be read. {UNCHANGED}") from exc
    try:
        data = json.loads(content) if len(content) <= MAX_BYTES else None
    except (ValueError, RecursionError):
        data = None
    if not isinstance(data, dict) or data.get("app") != APP:
        raise StateFileError(f"That file isn't a Sekiro Tracker backup. {UNCHANGED}")
    version = data.get("format")
    if type(version) is int and version > FORMAT:
        raise StateFileError(f"That backup is from a newer version, so update the tracker first. {UNCHANGED}")
    try:
        return _checked(data)
    except (StateFileError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        if str(exc) == characters.NEWER_FILE:
            raise StateFileError(f"That backup is from a newer version, so update the tracker first. {UNCHANGED}") from exc
        raise StateFileError(f"That backup is damaged. {UNCHANGED}") from exc


def _checked(data: dict) -> dict:
    parts = {key: data[key] for key in ("characters", "totals", "settings")}
    if data["format"] != FORMAT or not all(isinstance(part, dict) and _is_sane(part) for part in parts.values()):
        raise StateFileError("wrong shape")
    accounts = characters.check_backup(parts["characters"])["accounts"]
    totals = account_materials.check_backup(parts["totals"])
    for account in {*accounts, *totals}:
        if not (account.isascii() and account.isdecimal() and is_steam_id64(int(account))):
            raise StateFileError("wrong account")
    for account in accounts.values():
        if type(account.get("notice", False)) is not bool:
            raise StateFileError("wrong account")
        for slot, character in account["slots"].items():
            names = [row["name"] for row in (character, *character["previous"])]
            flags = [character.get(key, False) for key in ("ask", "empty")]
            if slot not in SLOTS or any(type(flag) is not bool for flag in flags) or any(len(name) > MAX_NAME for name in names):
                raise StateFileError("wrong character")
    return {
        "characters": {"accounts": accounts},
        "totals": totals,
        "settings": app_settings.check_backup(parts["settings"]),
    }


def _is_sane(value) -> bool:
    if isinstance(value, dict):
        return all(len(key) <= MAX_TEXT and _is_sane(row) for key, row in value.items())
    if isinstance(value, list):
        return all(map(_is_sane, value))
    if isinstance(value, str):
        return len(value) <= MAX_TEXT
    return value is None or isinstance(value, int) and 0 <= value <= MAX_NUMBER


def can_undo(folder: Path) -> bool:
    return (folder / UNDO_NAME).exists()


def restore(folder: Path) -> None:
    global _chosen
    saved, _chosen = _chosen, None
    if saved is None:
        raise StateFileError(f"Choose the backup again. {UNCHANGED}")
    undo = folder / UNDO_NAME
    with STATE_LOCK:
        totals = account_materials.with_backup(folder, saved["totals"])
        new = {
            characters.FILE_NAME: characters.with_backup(folder, saved["characters"]),
            account_materials.FILE_NAME: totals,
            account_materials.COPY_NAME: totals,
            "settings.json": app_settings.with_backup(saved["settings"]),
        }
        try:
            before = {name: _content(path) for name, path in _paths(folder).items()}
            older_undo = _content(undo)
            save_json(undo, before)
        except OSError as exc:
            raise StateFileError(f"Your current data couldn't be copied first. {UNCHANGED}") from exc
        try:
            for name, path in _paths(folder).items():
                save_json(path, new[name])
        except OSError as exc:
            _put_back(folder, before, "The restore didn't work. Use Undo restore to get your data back")
            with suppress(OSError):
                _write(undo, older_undo)
            raise StateFileError(f"The restore didn't work. {UNCHANGED}") from exc


def undo_restore(folder: Path) -> None:
    undo = folder / UNDO_NAME
    with STATE_LOCK:
        before = load_json(undo, None)
        names = _paths(folder)
        if before is None:
            raise StateFileError("There's no restore to undo")
        if before.keys() != names.keys() or not all(text is None or isinstance(text, str) for text in before.values()):
            raise StateFileError(f"{UNDO_NAME} is damaged or can't be read")
        kept = app_settings.with_backup({})
        _put_back(folder, before, "The undo didn't finish. Try it again")
        settings = {key: value for key, value in app_settings.load().items() if key not in ("savePath", "window")}
        try:
            save_json(app_settings.SETTINGS_PATH, settings | kept)
            undo.unlink()
        except OSError as exc:
            raise StateFileError("The undo didn't finish. Try it again") from exc


def _content(path: Path) -> str | None:
    try:
        return path.read_bytes().decode("latin-1")
    except FileNotFoundError:
        return None


def _write(path: Path, content: str | None) -> None:
    if content is None:
        path.unlink(missing_ok=True)
        return
    tmp = path.with_suffix(".tmp")
    try:
        tmp.write_bytes(content.encode("latin-1"))
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _put_back(folder: Path, before: dict, problem: str) -> None:
    failed = None
    for name, path in _paths(folder).items():
        try:
            _write(path, before[name])
        except (OSError, UnicodeError) as exc:
            failed = exc
    if failed:
        raise StateFileError(problem) from failed

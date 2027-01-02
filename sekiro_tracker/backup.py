import hashlib
import json
import os
import re
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from datetime import date
from pathlib import Path
from secrets import token_hex
from typing import BinaryIO

import webview

from . import STATE_LOCK, UNFINISHED, UNFINISHED_NAME, StateFileError, load_json, refuse_if_unfinished
from . import account_materials, app_settings, characters, save_picker, updater
from .steam_achievements import is_steam_id64

APP, FORMAT = "Sekiro Tracker", 1
UNDO_NAME, LOCK_NAME = "before_restore.json", "tracker.lock"
FILE_TYPES = ("Sekiro Tracker backups (*.json)",)
MAX_BYTES, MAX_NUMBER, MAX_TEXT = 5_000_000, 10**9, 200
KEYS = {"app", "format", "characters", "totals", "settings"}
UNCHANGED = "Nothing was changed"
DAMAGED = "A restore didn't finish, and its copy is damaged. Check your names and ticks"
PUT_BACK = "A restore didn't finish, so your old data was put back"

_chosen: dict | None = None
_held: dict[Path, BinaryIO] = {}
_notice = ""
_recovery = 0
_outcome = ""


class PutBackError(StateFileError):
    pass


def on_change() -> None:
    pass


def _take_lock(folder: Path) -> None:
    unusable = f"The tracker couldn't use its own folder. {UNCHANGED}"
    try:
        file = open(folder / LOCK_NAME, "ab")
    except OSError as exc:
        raise StateFileError(unusable) from exc
    try:
        updater.lock_file(file)
    except OSError as exc:
        file.close()
        in_use = isinstance(exc, (BlockingIOError, PermissionError))
        raise StateFileError("The tracker is already open. Use that window" if in_use else unusable) from exc
    _held[folder] = file


def _recovered(outcome: str) -> None:
    global _notice, _recovery, _outcome
    _recovery, _outcome = _recovery + 1, outcome
    _notice = DAMAGED if outcome == DAMAGED else ""


def _take_over(folder: Path) -> None:
    with STATE_LOCK:
        if folder in _held:
            return
        _take_lock(folder)
        found = (folder / UNFINISHED_NAME).exists()
        try:
            if finish(folder):
                _recovered(PUT_BACK)
        except StateFileError as exc:
            print(f"Could not finish a restore: {exc}")
    if found:
        on_change()


def owns(folder: Path) -> bool:
    try:
        _take_over(folder)
    except StateFileError:
        return False
    return True


def take_notice() -> str:
    global _notice
    notice, _notice = _notice, ""
    return notice


def recovery() -> dict:
    with STATE_LOCK:
        return {"recovery": _recovery, "outcome": _outcome}


def _refuse_old_page(page: int) -> None:
    with STATE_LOCK:
        if page != _recovery:
            raise (PutBackError if _outcome == PUT_BACK else StateFileError)(_outcome)


def _start(folder: Path, page: int) -> None:
    _take_over(folder)
    _refuse_old_page(page)


@contextmanager
def _replacing(page: int) -> Iterator[None]:
    allowed = False
    try:
        with STATE_LOCK:
            _refuse_old_page(page)
            allowed = True
            yield
    finally:
        if allowed:
            on_change()


def _paths(folder: Path) -> dict[str, Path]:
    names = (characters.FILE_NAME, account_materials.FILE_NAME, account_materials.COPY_NAME)
    return {name: folder / name for name in names} | {"settings.json": app_settings.SETTINGS_PATH}


def _documents() -> str:
    folder = Path.home() / "Documents"
    return str(folder if folder.is_dir() else Path.home())


def collect(folder: Path) -> dict:
    with STATE_LOCK:
        refuse_if_unfinished(folder)
        settings = load_json(app_settings.SETTINGS_PATH, {})
        return {
            "app": APP,
            "format": FORMAT,
            "characters": characters.to_back_up(folder),
            "totals": account_materials.to_back_up(folder),
            "settings": app_settings.valid_values(settings),
        }


def back_up(folder: Path, window: webview.Window, page: int) -> str | None:
    _start(folder, page)
    _own_backup(folder)
    picked = save_picker.ask(
        window,
        dialog_type=webview.FileDialog.SAVE,
        directory=_documents(),
        save_filename=f"Sekiro Tracker backup {date.today()}.json",
        file_types=FILE_TYPES,
    )
    with STATE_LOCK:
        _refuse_old_page(page)
        data = _own_backup(folder)
    return write(folder, Path(picked), data)


def _own_backup(folder: Path) -> dict:
    data = collect(folder)
    try:
        _checked(data)
    except (StateFileError, KeyError, TypeError) as exc:
        raise StateFileError("Some of the tracker's own data is damaged, so no backup was made") from exc
    return data


def _is_same(one: Path, other: Path) -> bool:
    try:
        return os.path.samefile(one, other)
    except OSError:
        return False


def _reason_to_refuse(folder: Path, path: Path) -> str | None:
    own = [*_paths(folder).values(), folder / UNDO_NAME, folder / UNFINISHED_NAME]
    if any(_is_same(path.parent, file.parent) for file in own) or any(_is_same(path, file) for file in own):
        return "The tracker keeps its own files in that folder. Choose another one"
    save = app_settings.save_path()
    try:
        with open(path, "rb") as file:
            is_game_save = file.read(4) == b"BND4"
    except FileNotFoundError:
        is_game_save = False
    except OSError:
        return "The backup couldn't be saved there. Choose another folder"
    if is_game_save or (save and _is_same(path, save)):
        return "That's a game save, so nothing was written. Choose another name"
    return None


def write(folder: Path, path: Path, data: dict) -> str | None:
    if path.suffix.lower() != ".json":
        path = path.with_name(f"{path.name}.json")
        if path.exists():
            return f"{path.name} already exists. Choose another name"
    if refused := _reason_to_refuse(folder, path):
        return refused
    tmp = path.with_name(f"{path.name}.{token_hex(4)}.tmp")
    try:
        with open(tmp, "x") as file:
            json.dump(data, file, indent=2)
            _reach_the_disk(file)
        if refused := _reason_to_refuse(folder, path):
            return refused
        os.replace(tmp, path)
    except OSError:
        return "The backup couldn't be saved there. Choose another folder"
    finally:
        with suppress(OSError):
            tmp.unlink(missing_ok=True)
    return None


def choose(folder: Path, window: webview.Window, page: int) -> str | None:
    global _chosen
    _start(folder, page)
    refuse_if_unfinished(folder)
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
    if data.keys() != KEYS or type(data["format"]) is not int or data["format"] != FORMAT:
        raise StateFileError("wrong shape")
    parts = {key: data[key] for key in ("characters", "totals", "settings")}
    if not all(isinstance(part, dict) and _is_sane(part) for part in parts.values()):
        raise StateFileError("wrong shape")
    checked = {
        "characters": characters.check_backup(parts["characters"]),
        "totals": account_materials.check_backup(parts["totals"]),
        "settings": app_settings.check_backup(parts["settings"]),
    }
    accounts = checked["characters"]["accounts"]
    for account in {*accounts, *checked["totals"]}:
        if not (account.isascii() and account.isdecimal() and is_steam_id64(int(account))):
            raise StateFileError("wrong account")
    found = [account["slots"] for account in accounts.values()]
    if not all(re.fullmatch("[0-9a-f]{16}", character["id"]) for slots in found for character in slots.values()):
        raise StateFileError("wrong character")
    found += [entry["slots"] for rows in checked["totals"].values() for entry in rows.values()]
    if any(slot not in app_settings.SLOTS for slots in found for slot in slots):
        raise StateFileError("wrong slot")
    return checked


def _is_sane(value) -> bool:
    if isinstance(value, dict):
        return all(len(key) <= MAX_TEXT and _is_sane(row) for key, row in value.items())
    if isinstance(value, list):
        return all(map(_is_sane, value))
    if isinstance(value, str):
        return len(value) <= MAX_TEXT
    return value is None or isinstance(value, int) and 0 <= value <= MAX_NUMBER


def can_undo(folder: Path) -> bool:
    return (folder / UNDO_NAME).exists() or (folder / UNFINISHED_NAME).exists()


def restore(folder: Path, page: int) -> None:
    global _chosen
    _start(folder, page)
    saved, _chosen = _chosen, None
    if saved is None:
        raise StateFileError(f"Choose the backup again. {UNCHANGED}")
    marker = folder / UNFINISHED_NAME
    with _replacing(page):
        refuse_if_unfinished(folder)
        totals = account_materials.with_backup(folder, saved["totals"])
        new = {
            characters.FILE_NAME: characters.with_backup(folder, saved["characters"]),
            account_materials.FILE_NAME: totals,
            account_materials.COPY_NAME: totals,
            "settings.json": app_settings.with_backup(saved["settings"]),
        }
        try:
            before = {name: _content(path) for name, path in _paths(folder).items()}
            _write(marker, json.dumps({"files": before, "sha256": _checksum(before)}))
        except OSError as exc:
            raise StateFileError(f"Your current data couldn't be copied first. {UNCHANGED}") from exc
        try:
            for name, path in _paths(folder).items():
                _write(path, json.dumps(new[name], indent=2))
            os.replace(marker, folder / UNDO_NAME)
        except OSError as exc:
            finish(folder)
            raise StateFileError(f"The restore didn't work. {UNCHANGED}") from exc


def undo_restore(folder: Path, page: int) -> None:
    try:
        _start(folder, page)
        with _replacing(page):
            _undo(folder)
    except PutBackError:
        return


def _undo(folder: Path) -> None:
    undo, marker = folder / UNDO_NAME, folder / UNFINISHED_NAME
    if finish(folder):
        _recovered(PUT_BACK)
        return
    if not undo.exists():
        raise StateFileError("There's no restore to undo")
    try:
        if _read_copy(undo) is None:
            raise StateFileError(f"The copy of your old data is damaged. {UNCHANGED}")
        os.replace(undo, marker)
    except OSError as exc:
        raise StateFileError(f"The undo didn't work. {UNCHANGED}") from exc
    finish(folder)


def finish(folder: Path) -> bool:
    marker = folder / UNFINISHED_NAME
    with STATE_LOCK:
        if not marker.exists():
            return False
        try:
            before = _read_copy(marker)
            if before is None:
                os.replace(marker, folder / f"damaged_restore_copy_{token_hex(4)}.json")
                _recovered(DAMAGED)
                raise StateFileError(DAMAGED)
            before["settings.json"] = _with_current_places(before["settings.json"])
            for name, path in _paths(folder).items():
                _write(path, before[name])
            marker.unlink()
        except OSError as exc:
            raise StateFileError(UNFINISHED) from exc
        return True


def _checksum(files: dict[str, str | None]) -> str:
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def _read_copy(path: Path) -> dict | None:
    content = path.read_bytes()
    try:
        copy = json.loads(content)
        files = copy["files"]
        is_whole = copy["sha256"] == _checksum(files) and files.keys() == _paths(path.parent).keys()
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return None
    return files if is_whole else None


def _with_current_places(before: str | None) -> str | None:
    try:
        now = load_json(app_settings.SETTINGS_PATH, {})
        old = json.loads(before.encode("latin-1")) if before else {}
    except (StateFileError, ValueError):
        return before
    if not isinstance(old, dict):
        return before
    kept = {key: value for key, value in now.items() if key in app_settings.PLACES}
    joined = {key: value for key, value in old.items() if key not in app_settings.PLACES} | kept
    return before if joined == old else json.dumps(joined, indent=2)


def _content(path: Path) -> str | None:
    try:
        return path.read_bytes().decode("latin-1")
    except FileNotFoundError:
        return None


def _reach_the_disk(file) -> None:
    file.flush()
    os.fsync(file.fileno())


def _write(path: Path, content: str | None) -> None:
    if content is None:
        path.unlink(missing_ok=True)
        return
    tmp = path.with_suffix(".tmp")
    try:
        with open(tmp, "wb") as file:
            file.write(content.encode("latin-1"))
            _reach_the_disk(file)
        os.replace(tmp, path)
    finally:
        with suppress(OSError):
            tmp.unlink(missing_ok=True)

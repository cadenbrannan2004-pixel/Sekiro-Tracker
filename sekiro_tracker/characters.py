from copy import deepcopy
from pathlib import Path
from secrets import token_hex

from . import STATE_LOCK, StateFileError, load_json, save_json

FILE_NAME = "characters.json"
OLD_NAMES = "slot_names.json"
OLD_ENDINGS = "ending_state.json"
VERSION = 2
SPLIT_STEP, NEW_STEP = "purification_owl_father", "purification_bell_charm"
NEWER_FILE = "Your names and ending ticks are safe, but this version of the app is too old to show them. Update the app to use them"
CHANGED_FILE = "Something else changed your names or ticks at the same time, so nothing was saved"
UNKNOWN_ACCOUNT = "The tracker can't tell which Steam account owns this save, so names and ending ticks are turned off"


class ChangedError(Exception):
    pass


def _is_ticks(value) -> bool:
    return isinstance(value, dict) and all(isinstance(tick, bool) for tick in value.values())


def _is_content(value) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("name"), str)
        and _is_ticks(value.get("endings"))
        and isinstance(value.get("owed"), list)
    )


def _is_character(value) -> bool:
    return (
        _is_content(value)
        and isinstance(value.get("id"), str)
        and (value.get("play_time") is None or type(value["play_time"]) is int)
        and isinstance(value.get("previous"), list)
        and all(map(_is_content, value["previous"]))
    )


def _is_account(value) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("slots"), dict)
        and all(map(_is_character, value["slots"].values()))
    )


def _split_step(ticks: dict[str, bool]) -> dict[str, bool]:
    return {NEW_STEP: ticks[SPLIT_STEP]} | ticks if SPLIT_STEP in ticks else ticks


def _upgrade(data: dict) -> None:
    for account in data["accounts"].values():
        for character in account["slots"].values():
            for content in (character, *character["previous"]):
                content["endings"] = _split_step(content["endings"])
    data["version"] = VERSION


def _read(folder: Path) -> dict:
    return load_json(folder / FILE_NAME, {"version": VERSION, "claimed": False, "accounts": {}})


def _load(folder: Path) -> tuple[dict, dict]:
    read = _read(folder)
    return read, _checked(read)


def _checked(read: dict) -> dict:
    data = deepcopy(read)
    version = data.get("version")
    if type(version) is int and version > VERSION:
        raise StateFileError(NEWER_FILE)
    if not (
        ("version" not in data or version == VERSION)
        and isinstance(data.get("claimed"), bool)
        and isinstance(data.get("accounts"), dict)
        and all(map(_is_account, data["accounts"].values()))
    ):
        raise StateFileError(f"{FILE_NAME} is damaged or can't be read")
    if "version" not in data:
        _upgrade(data)
    return data


def _save_changes(folder: Path, read: dict, data: dict) -> None:
    if data == read:
        return
    if _read(folder) != read:
        raise StateFileError(CHANGED_FILE)
    save_json(folder / FILE_NAME, data)


def _without_old_files(character: dict) -> dict:
    previous = [row | {"owed": []} for row in character["previous"] if _content(row)]
    return character | {"id": token_hex(8), "owed": [], "previous": previous}


def _only_own_data(accounts: dict) -> dict:
    return {
        id: account | {"slots": {slot: _without_old_files(row) for slot, row in account["slots"].items()}}
        for id, account in accounts.items()
    }


def to_back_up(folder: Path) -> dict:
    _, data = _load(folder)
    return {"version": VERSION, "claimed": True, "accounts": _only_own_data(data["accounts"])}


def check_backup(saved: dict) -> dict:
    data = _checked(saved)
    return data | {"accounts": _only_own_data(data["accounts"])}


def with_backup(folder: Path, saved: dict) -> dict:
    try:
        _, data = _load(folder)
    except StateFileError as exc:
        if str(exc) == NEWER_FILE:
            raise
        data = {"version": VERSION, "accounts": {}}
    return data | {"claimed": True, "accounts": data["accounts"] | saved["accounts"]}


def _load_old(folder: Path, name: str) -> dict:
    old = load_json(folder / name, None)
    if old is None:
        raise StateFileError(f"{name} is missing")
    valid = _is_ticks(old) if name == OLD_ENDINGS else all(isinstance(v, str) for v in old.values())
    if not valid:
        raise StateFileError(f"{name} is damaged or can't be read")
    return old


def _new_character(play_time: int | None) -> dict:
    return _blank() | {"id": token_hex(8), "play_time": play_time, "previous": []}


def _content(character: dict) -> dict | None:
    if not character["name"] and not any(character["endings"].values()):
        return None
    return {key: character[key] for key in ("name", "endings", "owed")}


def _set_aside(character: dict, replacement: dict) -> None:
    current = _content(character)
    if current:
        character["previous"].append(current)
    elif character["owed"]:
        character["previous"].insert(0, {key: character[key] for key in ("name", "endings", "owed")})
    character |= replacement


def _blank() -> dict:
    return {"name": "", "endings": {}, "owed": []}


def _notice_change(character: dict, play_time: int | None) -> None:
    before = character["play_time"]
    dropped = play_time is not None and before is not None and play_time < before
    if character.pop("empty", False) or dropped:
        character["id"] = token_hex(8)
        if _content(character):
            character["ask"] = True
        else:
            _set_aside(character, _blank())
    if play_time is not None:
        character["play_time"] = play_time


def _claim_old_files(folder: Path, data: dict, account: dict) -> None:
    data["claimed"] = True
    characters = account["slots"]
    for character in characters.values():
        character["owed"] = [file for file in (OLD_NAMES, OLD_ENDINGS) if (folder / file).exists()]
    try:
        names = _load_old(folder, OLD_NAMES)
    except StateFileError:
        return
    for slot in names.keys() - characters.keys():
        characters[slot] = _new_character(None) | {"empty": True, "owed": [OLD_NAMES]}


def _owed(account: dict, file: str) -> list[tuple[str, dict]]:
    return [(slot, content)
            for slot, character in account["slots"].items()
            for content in (character, *character["previous"])
            if file in content["owed"]]


def _copy_old_files(folder: Path, data: dict) -> None:
    for file in (OLD_NAMES, OLD_ENDINGS):
        owed = [(account, *row) for account in data["accounts"].values() for row in _owed(account, file)]
        if not owed:
            continue
        try:
            old = _load_old(folder, file)
        except StateFileError:
            continue
        for account, slot, content in owed:
            content["owed"].remove(file)
            if file == OLD_NAMES:
                content["name"] = old.get(slot, "")
            elif any(old.values()):
                content["endings"] = _split_step(old) | content["endings"]
                account["notice"] = True
            character = account["slots"][slot]
            character["previous"] = [row for row in character["previous"] if _content(row) or row["owed"]]


def retry_old_files(folder: Path) -> None:
    with STATE_LOCK:
        read, data = _load(folder)
        _copy_old_files(folder, data)
        _save_changes(folder, read, data)


def update(folder: Path, account: str | None, slots: dict[str, dict]) -> None:
    if account is None:
        return
    with STATE_LOCK:
        read, data = _load(folder)
        record = data["accounts"].setdefault(account, {"slots": {}})
        for slot, character in record["slots"].items():
            if slot not in slots:
                character["empty"] = True
        for slot, seen in slots.items():
            play_time = seen["stats"].get("play_time")
            if slot in record["slots"]:
                _notice_change(record["slots"][slot], play_time)
            else:
                record["slots"][slot] = _new_character(play_time)
        if slots and not data["claimed"]:
            _claim_old_files(folder, data, record)
        _copy_old_files(folder, data)
        _save_changes(folder, read, data)


def _summary(content: dict) -> dict:
    return {"name": content["name"], "ticks": sum(content["endings"].values())}


def _last(character: dict) -> dict | None:
    return _content(character["previous"][-1]) if character["previous"] else None


def _show(character: dict) -> dict:
    shown = {"id": character["id"], "name": "", "endings": []}
    if character.get("ask"):
        return shown | {"ask": _summary(character)}
    shown["name"] = character["name"]
    shown["endings"] = [id for id, ticked in character["endings"].items() if ticked]
    if _last(character):
        shown["previous"] = _summary(character["previous"][-1])
    return shown


def show(folder: Path, account: str | None, slots: dict[str, dict]) -> dict:
    result = {"characters": {}, "characters_error": "", "copied_notice": False}
    if not slots:
        return result
    if account is None:
        return result | {"characters_error": UNKNOWN_ACCOUNT}
    try:
        _, data = _load(folder)
    except StateFileError as exc:
        return result | {"characters_error": str(exc)}
    record = data["accounts"].get(account, {"slots": {}})
    result["characters"] = {id: _show(row) for id, row in record["slots"].items() if id in slots}
    result["copied_notice"] = record.get("notice", False)
    result["characters_error"] = ". ".join(
        f"Your earlier {what} couldn't be copied. {file} is damaged or can't be read"
        for file, what in ((OLD_NAMES, "names"), (OLD_ENDINGS, "ending ticks")) if _owed(record, file) and (folder / file).exists())
    return result


def edit(folder: Path, account: str | None, slot: str, id: str, change) -> None:
    if account is None:
        raise ChangedError(UNKNOWN_ACCOUNT)
    with STATE_LOCK:
        read, data = _load(folder)
        character = data["accounts"].get(account, {"slots": {}})["slots"].get(slot)
        if character is None or character["id"] != id:
            raise ChangedError("The character in this slot changed")
        change(character)
        _save_changes(folder, read, data)


def _need_no_question(character: dict) -> None:
    if character.get("ask"):
        raise ChangedError("Say whether this is the same character first")


def rename(name: str):
    def change(character: dict) -> None:
        _need_no_question(character)
        character["name"] = name
        character["owed"] = [file for file in character["owed"] if file != OLD_NAMES]

    return change


def tick(requirement: str, checked: bool):
    def change(character: dict) -> None:
        _need_no_question(character)
        character["endings"][requirement] = checked

    return change


def same(character: dict) -> None:
    if not character.pop("ask", False):
        raise ChangedError("This was already answered")
    character["id"] = token_hex(8)


def new(character: dict) -> None:
    same(character)
    _set_aside(character, _blank())


def undo(character: dict) -> None:
    _need_no_question(character)
    if not _last(character):
        raise ChangedError("There's nothing to bring back")
    _set_aside(character, character["previous"].pop())
    character["id"] = token_hex(8)


ANSWERS = {"same": same, "new": new, "undo": undo}


def dismiss_notice(folder: Path, account: str | None) -> None:
    with STATE_LOCK:
        read, data = _load(folder)
        if data["accounts"].get(account, {}).pop("notice", False):
            _save_changes(folder, read, data)

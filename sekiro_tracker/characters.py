from copy import deepcopy
from pathlib import Path
from secrets import token_hex

from . import STATE_LOCK, StateFileError, load_json, save_json

FILE_NAME = "characters.json"
OLD_NAMES = "slot_names.json"
OLD_ENDINGS = "ending_state.json"
UNKNOWN_ACCOUNT = "The tracker can't tell which Steam account this save belongs to, so names and ending ticks can't be shown or saved"


class ChangedError(Exception):
    pass


def _is_ticks(value) -> bool:
    return isinstance(value, dict) and all(isinstance(tick, bool) for tick in value.values())


def _is_content(value) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("name"), str)
        and _is_ticks(value.get("endings"))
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


def _load(folder: Path) -> dict:
    data = load_json(folder / FILE_NAME, {"copied": [], "accounts": {}})
    if not (
        isinstance(data.get("copied"), list)
        and isinstance(data.get("accounts"), dict)
        and all(map(_is_account, data["accounts"].values()))
    ):
        raise StateFileError(f"{FILE_NAME} is damaged or can't be read")
    return data


def _load_old(folder: Path, name: str) -> dict:
    old = load_json(folder / name, {})
    valid = _is_ticks(old) if name == OLD_ENDINGS else all(isinstance(v, str) for v in old.values())
    if not valid:
        raise StateFileError(f"{name} is damaged or can't be read")
    return old


def _new_character(play_time: int | None) -> dict:
    return {"id": token_hex(8), "name": "", "endings": {}, "play_time": play_time, "previous": []}


def _content(character: dict) -> dict | None:
    if not character["name"] and not any(character["endings"].values()):
        return None
    return {"name": character["name"], "endings": character["endings"]}


def _notice_change(character: dict, play_time: int | None) -> None:
    before = character["play_time"]
    dropped = play_time is not None and before is not None and play_time < before
    if character.pop("empty", False) or dropped:
        character["id"] = token_hex(8)
        if _content(character):
            character["ask"] = True
    if play_time is not None:
        character["play_time"] = play_time


def _copy_old_files(folder: Path, data: dict, account: dict, slots: dict[str, dict]) -> None:
    characters = account["slots"]
    for file in (OLD_NAMES, OLD_ENDINGS):
        if file in data["copied"]:
            continue
        try:
            old = _load_old(folder, file)
        except StateFileError:
            continue
        if file == OLD_NAMES:
            for slot, name in old.items():
                if slot not in characters:
                    characters[slot] = _new_character(None) | {"empty": True}
                characters[slot]["name"] = characters[slot]["name"] or name
        elif any(old.values()):
            for slot in slots:
                characters[slot]["endings"] = old | characters[slot]["endings"]
            account["notice"] = True
        data["copied"].append(file)


def update(folder: Path, account: str | None, slots: dict[str, dict]) -> None:
    if account is None:
        return
    with STATE_LOCK:
        data = _load(folder)
        before = deepcopy(data)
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
        if slots:
            _copy_old_files(folder, data, record, slots)
        if data != before:
            save_json(folder / FILE_NAME, data)


def _summary(content: dict) -> dict:
    return {"name": content["name"], "ticks": sum(content["endings"].values())}


def _show(character: dict) -> dict:
    shown = {"id": character["id"], "name": "", "endings": []}
    if character.get("ask"):
        return shown | {"ask": _summary(character)}
    shown["name"] = character["name"]
    shown["endings"] = [id for id, ticked in character["endings"].items() if ticked]
    if character["previous"]:
        shown["previous"] = _summary(character["previous"][-1])
    return shown


def show(folder: Path, account: str | None, slots: dict[str, dict]) -> dict:
    result = {"characters": {}, "characters_error": "", "copied_notice": False}
    if not slots:
        return result
    if account is None:
        return result | {"characters_error": UNKNOWN_ACCOUNT}
    try:
        data = _load(folder)
    except StateFileError as exc:
        return result | {"characters_error": str(exc)}
    record = data["accounts"].get(account, {"slots": {}})
    result["characters"] = {id: _show(row) for id, row in record["slots"].items() if id in slots}
    result["copied_notice"] = record.get("notice", False)
    for file in (OLD_NAMES, OLD_ENDINGS):
        if file not in data["copied"]:
            try:
                _load_old(folder, file)
            except StateFileError as exc:
                result["characters_error"] = f"Your earlier {'names' if file == OLD_NAMES else 'ending ticks'} couldn't be copied. {exc}"
    return result


def edit(folder: Path, account: str | None, slot: str, id: str, change) -> None:
    if account is None:
        raise ChangedError(UNKNOWN_ACCOUNT)
    with STATE_LOCK:
        data = _load(folder)
        character = data["accounts"].get(account, {"slots": {}})["slots"].get(slot)
        if character is None or character["id"] != id:
            raise ChangedError("The character in this slot changed")
        change(character)
        save_json(folder / FILE_NAME, data)


def _need_no_question(character: dict) -> None:
    if character.get("ask"):
        raise ChangedError("Say whether this is the same character first")


def rename(name: str):
    def change(character: dict) -> None:
        _need_no_question(character)
        character["name"] = name

    return change


def tick(requirement: str, checked: bool):
    def change(character: dict) -> None:
        _need_no_question(character)
        character["endings"][requirement] = checked

    return change


def _set_aside(character: dict, replacement: dict) -> None:
    current = _content(character)
    if current:
        character["previous"].append(current)
    character |= replacement


def same(character: dict) -> None:
    if not character.pop("ask", False):
        raise ChangedError("This was already answered")
    character["id"] = token_hex(8)


def new(character: dict) -> None:
    same(character)
    _set_aside(character, {"name": "", "endings": {}})


def undo(character: dict) -> None:
    _need_no_question(character)
    if not character["previous"]:
        raise ChangedError("There's nothing to bring back")
    _set_aside(character, character["previous"].pop())
    character["id"] = token_hex(8)


ANSWERS = {"same": same, "new": new, "undo": undo}


def dismiss_notice(folder: Path, account: str | None) -> None:
    with STATE_LOCK:
        data = _load(folder)
        if data["accounts"].get(account, {}).pop("notice", False):
            save_json(folder / FILE_NAME, data)

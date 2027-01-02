from collections.abc import Callable
from pathlib import Path

from . import STATE_LOCK, StateFileError, identical, load_json, save_json
from .material_map import MATERIALS
from .steam_achievements import is_steam_id64

PLACES = {
    name: {str(min(place.flags)): place.total for places in areas.values() for place in places}
    for name, areas in MATERIALS.items()
}
FILE_NAME = "account_materials.json"
COPY_NAME = "account_materials.backup.json"
EMPTY = {"total": 0, "at_least": False, "places": {}}


def _is_count(value) -> bool:
    return type(value) is int and value >= 0


def _is_counts(value) -> bool:
    return isinstance(value, dict) and all(map(_is_count, value.values()))


def _is_slot(slot) -> bool:
    return (
        isinstance(slot, dict)
        and _is_count(slot.get("amount"))
        and (slot.get("play_time") is None or _is_count(slot["play_time"]))
        and _is_counts(slot.get("places"))
    )


def _is_entry(entry) -> bool:
    return (
        isinstance(entry, dict)
        and _is_count(entry.get("total"))
        and isinstance(entry.get("at_least"), bool)
        and _is_counts(entry.get("places"))
        and isinstance(entry.get("slots", {}), dict)
        and all(map(_is_slot, entry.get("slots", {}).values()))
    )


def _load(path: Path) -> tuple[dict | None, StateFileError | None]:
    try:
        records = load_json(path, None)
        if records is None:
            return None, None
        if not _is_records(records):
            raise StateFileError(f"{path.name} is damaged or can't be read")
    except StateFileError as exc:
        return None, exc
    return records, None


def _is_records(records) -> bool:
    return isinstance(records, dict) and all(
        isinstance(account, dict) and all(map(_is_entry, account.values()))
        for account in records.values()
    )


def to_back_up(folder: Path) -> dict:
    record, record_error = _load(folder / FILE_NAME)
    copy, copy_error = _load(folder / COPY_NAME)
    if record is None and copy is None and (record_error or copy_error):
        raise record_error or copy_error
    return {
        account: {name: _known_entry(name, entry) for name, entry in rows.items() if name in MATERIALS}
        for account, rows in _join(record or {}, copy or {}, _join_accounts).items()
        if not _is_old_folder_number(account)
    }


def _is_old_folder_number(account: str) -> bool:
    return account.isascii() and account.isdecimal() and not is_steam_id64(int(account))


def _known_places(name: str, places: dict[str, int]) -> dict[str, int]:
    return {id: min(count, PLACES[name][id]) for id, count in places.items() if id in PLACES[name]}


def _known_entry(name: str, entry: dict) -> dict:
    slots = {
        id: {
            "amount": slot["amount"],
            "play_time": slot.get("play_time"),
            "places": _known_places(name, slot["places"]),
        }
        for id, slot in entry.get("slots", {}).items()
    }
    return {
        "total": entry["total"],
        "at_least": entry["at_least"],
        "places": _known_places(name, entry["places"]),
        "slots": slots,
    }


def check_backup(saved: dict) -> dict:
    if not _is_records(saved) or any(
        name not in MATERIALS or not identical(entry, _known_entry(name, entry))
        for rows in saved.values()
        for name, entry in rows.items()
    ):
        raise StateFileError("the account totals have the wrong shape")
    return saved


def with_backup(folder: Path, saved: dict) -> dict:
    record, _ = _load(folder / FILE_NAME)
    copy, _ = _load(folder / COPY_NAME)
    return _join(_join(record or {}, copy or {}, _join_accounts), saved, _join_accounts)


def account_of(save_owner: int | None, slots: dict[str, dict]) -> str | None:
    owners = {slot["stats"].get("steam_id") for slot in slots.values()}
    owner = save_owner or (owners.pop() if len(owners) == 1 else None)
    return str(owner) if owner and is_steam_id64(owner) else None


def _raise_counts(old: dict[str, int], new: dict[str, int]) -> dict[str, int]:
    return old | {key: max(count, old.get(key, 0)) for key, count in new.items()}


def _seen_now(name: str, slots: dict[str, dict]) -> dict:
    characters = {}
    places: dict[str, int] = {}
    for slot_id, slot in slots.items():
        row = slot["report"]["quantity_targets"][name]
        found = {
            place["id"]: place["found"]
            for area in row["run"]["areas"]
            for place in area["places"]
            if place["found"]
        }
        places = _raise_counts(places, found)
        characters[slot_id] = row["collected"] | {
            "play_time": slot["stats"].get("play_time"),
            "places": found,
        }
    return {
        "total": sum(character["amount"] or 0 for character in characters.values()),
        "at_least": any(character["at_least"] for character in characters.values()),
        "readable": all(character["readable"] for character in characters.values()),
        "places": places,
        "slots": characters,
    }


def _dropped(old: dict[str, int], new: dict[str, int]) -> bool:
    return any(new.get(key, 0) < count for key, count in old.items())


def _replaced(old: dict, new: dict | None) -> bool:
    if new is None:
        return True
    if not new["readable"]:
        return False
    return (
        new["amount"] < old["amount"]
        or (new["play_time"] or 0) < (old["play_time"] or 0)
        or _dropped(old["places"], new["places"])
    )


def _remember(old: dict | None, new: dict) -> dict:
    if new["readable"] or not old:
        return {
            "amount": new["amount"] or 0,
            "play_time": new["play_time"],
            "places": new["places"],
        }
    return {
        "amount": max(old["amount"], new["amount"] or 0),
        "play_time": old["play_time"],
        "places": _raise_counts(old["places"], new["places"]),
    }


def _merge(old: dict, now: dict) -> dict:
    before = old.get("slots", {})
    lost = any(_replaced(slot, now["slots"].get(id)) for id, slot in before.items()) or (
        now["readable"]
        and (now["total"] < old["total"] or _dropped(old["places"], now["places"]))
    )
    return {
        "total": max(old["total"], now["total"]),
        "at_least": old["at_least"]
        or lost
        or any(slot["at_least"] for slot in now["slots"].values() if slot["readable"]),
        "places": _raise_counts(old["places"], now["places"]),
        "slots": {id: _remember(before.get(id), slot) for id, slot in now["slots"].items()},
    }


def _join_slots(one: dict, other: dict) -> dict:
    return {
        "amount": max(one["amount"], other["amount"]),
        "play_time": max(one["play_time"] or 0, other["play_time"] or 0),
        "places": _raise_counts(one["places"], other["places"]),
    }


def _join_entries(one: dict, other: dict) -> dict:
    if one == other:
        return one
    return {
        "total": max(one["total"], other["total"]),
        "at_least": one["at_least"] or other["at_least"],
        "places": _raise_counts(one["places"], other["places"]),
        "slots": _join(one.get("slots", {}), other.get("slots", {}), _join_slots),
    }


def _join_accounts(one: dict, other: dict) -> dict:
    return _join(one, other, _join_entries)


def _join(one: dict, other: dict, both: Callable[[dict, dict], dict]) -> dict:
    return one | {key: both(one[key], row) if key in one else row for key, row in other.items()}


def _show(entry: dict, now: dict, saved: bool) -> dict:
    return {
        "total": entry["total"] if entry["total"] or (saved and now["readable"]) else None,
        "at_least": not saved
        or entry["at_least"]
        or now["at_least"]
        or now["total"] < entry["total"],
        "places": entry["places"],
        "saved": saved,
    }


def _save(path: Path, records: dict) -> StateFileError | None:
    try:
        save_json(path, records)
    except OSError:
        return StateFileError(f"{path.name} can't be saved")
    return None


def update(
    path: Path, account: str | None, slots: dict[str, dict]
) -> tuple[dict[str, dict], StateFileError | None]:
    copy_path = path.with_name(COPY_NAME)
    now = {name: _seen_now(name, slots) for name in MATERIALS}
    with STATE_LOCK:
        record, record_error = _load(path)
        copy, copy_error = _load(copy_path)
        records = _join(record or {}, copy or {}, _join_accounts)
        old = records.get(account, {}) if account else {}
        merged = {name: _merge(old.get(name, EMPTY), row) for name, row in now.items()}
        usable = record is not None or copy is not None or not (record_error or copy_error)
        if account and usable:
            records |= {account: old | merged}
            if record_error is None and record != records:
                record_error = _save(path, records)
            if copy_error is None and copy != records:
                copy_error = _save(copy_path, records)
    saved = account is not None and usable and record_error is None
    return {name: _show(merged[name], now[name], saved) for name in now}, record_error or copy_error

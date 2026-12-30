from pathlib import Path

from . import STATE_LOCK, StateFileError, load_json, save_json
from .material_map import MATERIALS

FILE_NAME = "account_materials.json"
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


def _load(path: Path) -> dict:
    records = load_json(path, {})
    for account in records.values():
        if not isinstance(account, dict) or not all(map(_is_entry, account.values())):
            raise StateFileError(f"{path.name} is damaged or can't be read")
    return records


def _account(save_owner: int | None, slots: dict[str, dict]) -> str | None:
    owners = {slot["stats"].get("steam_id") for slot in slots.values()}
    owner = save_owner or (owners.pop() if len(owners) == 1 else None)
    return str(owner) if owner else None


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


def _last_shown(state_path: Path, account: str | None) -> dict[str, dict]:
    try:
        state = load_json(state_path, {})
    except StateFileError:
        return {}
    shown = state.get("account_materials")
    if not account or state.get("account") != account or not isinstance(shown, dict):
        return {}
    return {name: entry for name, entry in shown.items() if _is_entry(entry)}


def _recover(record: dict | None, shown: dict | None) -> dict:
    record = record or EMPTY
    if not shown:
        return record
    if shown["total"] <= record["total"] and not _dropped(shown["places"], record["places"]):
        return record
    return record | {
        "total": max(record["total"], shown["total"]),
        "at_least": True,
        "places": _raise_counts(record["places"], shown["places"]),
    }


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


def update(
    path: Path, state_path: Path, save_owner: int | None, slots: dict[str, dict]
) -> tuple[dict, StateFileError | None]:
    account = _account(save_owner, slots)
    now = {name: _seen_now(name, slots) for name in MATERIALS}
    with STATE_LOCK:
        shown = _last_shown(state_path, account)
        try:
            records = _load(path)
            error = None
        except StateFileError as exc:
            records, error = {}, exc
        old = records.get(account, {}) if account else {}
        merged = {
            name: _merge(_recover(old.get(name), shown.get(name)), row)
            for name, row in now.items()
        }
        saved = account is not None and error is None
        if saved and old | merged != old:
            save_json(path, records | {account: old | merged})
    materials = {name: _show(merged[name], now[name], saved) for name in now}
    return {"account": account, "account_materials": materials}, error

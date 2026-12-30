from pathlib import Path

from . import STATE_LOCK, StateFileError, load_json, save_json
from .material_map import MATERIALS

FILE_NAME = "account_materials.json"


def _is_count(value) -> bool:
    return type(value) is int and value >= 0


def _is_entry(entry) -> bool:
    return (
        isinstance(entry, dict)
        and _is_count(entry.get("total"))
        and isinstance(entry.get("at_least"), bool)
        and isinstance(entry.get("places"), dict)
        and all(_is_count(amount) for amount in entry["places"].values())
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


def _seen_now(name: str, slots: dict[str, dict]) -> dict:
    rows = [slot["report"]["quantity_targets"][name] for slot in slots.values()]
    collected = [row["collected"] for row in rows]
    amounts = [character["amount"] for character in collected]
    places: dict[str, int] = {}
    for row in rows:
        for area in row["run"]["areas"]:
            for place in area["places"]:
                if place["found"]:
                    places[place["id"]] = max(place["found"], places.get(place["id"], 0))
    return {
        "total": sum(amount or 0 for amount in amounts),
        "known": not amounts or any(amount is not None for amount in amounts),
        "at_least": any(character["at_least"] for character in collected),
        "readable": all(character["readable"] for character in collected),
        "places": places,
    }


def _merge(old: dict, now: dict) -> dict:
    lost = now["total"] < old["total"] or any(
        now["places"].get(place, 0) < amount for place, amount in old["places"].items()
    )
    return {
        "total": max(old["total"], now["total"]),
        "at_least": old["at_least"] or now["readable"] and (now["at_least"] or lost),
        "places": old["places"]
        | {
            place: max(amount, old["places"].get(place, 0))
            for place, amount in now["places"].items()
        },
    }


def _show(entry: dict, now: dict, saved: bool) -> dict:
    return {
        "total": entry["total"] if entry["total"] or now["known"] else None,
        "at_least": entry["at_least"] or now["at_least"] or now["total"] < entry["total"],
        "places": entry["places"],
        "saved": saved,
    }


def update(
    path: Path, save_owner: int | None, slots: dict[str, dict]
) -> tuple[dict[str, dict], StateFileError | None]:
    now = {name: _seen_now(name, slots) for name in MATERIALS}
    account = _account(save_owner, slots)
    empty = {"total": 0, "at_least": False, "places": {}}
    with STATE_LOCK:
        try:
            records = _load(path)
            error = None
        except StateFileError as exc:
            records, account, error = {}, None, exc
        old = records.get(account, {}) if account else {}
        merged = {name: _merge(old.get(name, empty), row) for name, row in now.items()}
        if account and old | merged != old:
            save_json(path, records | {account: old | merged})
    return {name: _show(merged[name], now[name], account is not None) for name in now}, error

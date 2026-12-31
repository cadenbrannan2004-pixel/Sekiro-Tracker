
import time
from pathlib import Path

from . import PROJECT_ROOT, StateFileError, save_json
from . import account_materials, app_settings, characters
from .save_reader import read_save_file, extract_slot, find_active_slots, save_owner_steam_id64
from .achievements import build_report
from .stats_reader import read_stats
from .steam_achievements import STEAM_ID64_BASE

OUTPUT_PATH = PROJECT_ROOT / "achievement_state.json"
SNAPSHOT_FORMAT = 2


def _file_version(path: Path) -> tuple[int, int]:
    stat = path.stat()
    return stat.st_mtime_ns, stat.st_size


def update_snapshot(save_path: Path, last_version: tuple[int, int] | None) -> tuple[int, int]:
    version = _file_version(save_path)
    if version == last_version:
        characters.retry_old_files(OUTPUT_PATH.parent)
        return version

    data = read_save_file(save_path)
    if _file_version(save_path) != version:
        raise ValueError("save file changed while it was being read")

    slots = {}
    for idx in find_active_slots(data):
        slot = extract_slot(data, idx)
        slots[str(idx)] = {"stats": read_stats(slot), "report": build_report(slot)}

    owner = save_owner_steam_id64(save_path)
    materials, record_error = account_materials.update(
        OUTPUT_PATH.with_name(account_materials.FILE_NAME), owner, slots)
    account = account_materials.account_of(owner if owner and owner > STEAM_ID64_BASE else None, slots)
    characters_error = None
    try:
        characters.update(OUTPUT_PATH.parent, account, slots)
    except StateFileError as exc:
        characters_error = exc
    except OSError:
        characters_error = StateFileError(f"{characters.FILE_NAME} can't be saved")
    save_json(OUTPUT_PATH, {"format": SNAPSHOT_FORMAT, "updated": time.time(), "save_file": save_path.name, "slots": slots,
                            "account_materials": materials, "source": str(save_path), "account": account,
                            "characters_error": str(characters_error or "")})
    if record_error or characters_error:
        raise record_error or characters_error

    for idx, slot in slots.items():
        r = slot["report"]
        beads = sum(1 for b in r["prayer_beads"] if b["collected"])
        texts = [item for item in r["quantity_targets"].values() if item["checkbox"]]
        unread = any(item["complete"] is None for item in texts)
        found = "unknown" if unread else sum(1 for item in texts if item["complete"])
        print(f"Slot {idx}: {beads} prayer beads collected, "
              f"{found} / {len(texts)} texts and ninjutsu found")
    return version


def run():
    save_path = None
    last_version = None
    last_error = None

    while True:
        interval = app_settings.refresh_seconds()
        try:
            current = app_settings.save_path()
            if current != save_path:
                save_path, last_version, last_error = current, None, None
                print(f"Watching: {save_path}" if save_path else
                      "Could not auto-locate S0000.sl2. Set its location in the dashboard's Settings tab.")
            if save_path is not None:
                last_version = update_snapshot(save_path, last_version)
            last_error = None
        except Exception as exc:
            if str(exc) != last_error:
                last_error = str(exc)
                print(f"Could not update progress, will retry: {exc}")

        time.sleep(interval)


if __name__ == "__main__":
    run()

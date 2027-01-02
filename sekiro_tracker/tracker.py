
import os
import threading
import time
from pathlib import Path

from . import PROJECT_ROOT, StateFileError, save_json
from . import account_materials, app_settings, characters
from .save_reader import read_save_file, extract_slot, find_active_slots, save_owner_steam_id64
from .achievements import build_report
from .stats_reader import read_stats

OUTPUT_PATH = PROJECT_ROOT / "achievement_state.json"
SNAPSHOT_FORMAT = 3
FAILED_READS_BEFORE_WARNING = 3

save_problem: tuple[Path | None, str] | None = None
last_read: Path | None = None
read_again = threading.Event()


def _file_version(path: Path) -> tuple[int, int]:
    stat = path.stat()
    return stat.st_mtime_ns, stat.st_size


def update_snapshot(save_path: Path, last_version: tuple[int, int] | None) -> tuple[int, int]:
    global last_read
    version = _file_version(save_path)
    if version == last_version:
        try:
            characters.retry_old_files(OUTPUT_PATH.parent)
        except OSError as exc:
            raise StateFileError(f"{characters.FILE_NAME} can't be saved") from exc
        return version

    data = read_save_file(save_path)
    if _file_version(save_path) != version:
        raise ValueError("save file changed while it was being read")

    slots = {}
    for idx in find_active_slots(data):
        slot = extract_slot(data, idx)
        slots[str(idx)] = {"stats": read_stats(slot), "report": build_report(slot)}

    account = account_materials.account_of(save_owner_steam_id64(save_path), slots)
    materials, record_error = account_materials.update(
        OUTPUT_PATH.with_name(account_materials.FILE_NAME), account, slots)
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
    last_read = save_path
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


def problem_with(save_path: Path | None) -> str:
    problem = save_problem
    return problem[1] if problem and problem[0] == save_path else ""


def was_read(source: str | None) -> bool:
    return last_read is not None and str(last_read) == source


def run():
    global save_problem
    save_path = None
    last_version = None
    last_error = None
    failed_reads = 0

    while True:
        interval = app_settings.refresh_seconds()
        try:
            current = app_settings.save_path()
            if current != save_path:
                save_path, last_version, last_error, failed_reads = current, None, None, 0
                save_problem = None
                print(f"Watching: {save_path}")
            if save_path is None:
                raise FileNotFoundError("no Sekiro save was found")
            if read_again.is_set():
                read_again.clear()
                last_version = None
            last_version = update_snapshot(save_path, last_version)
            last_error, failed_reads, save_problem = None, 0, None
        except Exception as exc:
            failed_reads = 0 if isinstance(exc, StateFileError) else failed_reads + 1
            if failed_reads == 0:
                save_problem = None
            elif failed_reads >= FAILED_READS_BEFORE_WARNING:
                missing = save_path is None or not os.path.exists(save_path)
                save_problem = save_path, "missing" if missing else "unreadable"
            if str(exc) != last_error:
                last_error = str(exc)
                print(f"Could not update progress, will retry: {exc}")

        time.sleep(interval)


if __name__ == "__main__":
    run()

import json
import os
import threading
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STATE_LOCK = threading.RLock()
UNFINISHED_NAME = "restore_in_progress.json"
UNFINISHED = "A restore didn't finish. Restart the tracker to get your data back"


class StateFileError(Exception):
    pass


def identical(one, other) -> bool:
    return json.dumps(one, sort_keys=True) == json.dumps(other, sort_keys=True)


def refuse_if_unfinished(folder: Path) -> None:
    if (folder / UNFINISHED_NAME).exists():
        raise StateFileError(UNFINISHED)


def load_json(path: Path, default):
    try:
        with STATE_LOCK, open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        return default
    except (OSError, ValueError) as exc:
        raise StateFileError(f"{path.name} is damaged or can't be read") from exc
    if not isinstance(data, dict):
        raise StateFileError(f"{path.name} is damaged or can't be read")
    return data


def save_json(path: Path, data) -> None:
    tmp = path.with_suffix(".tmp")
    with STATE_LOCK:
        refuse_if_unfinished(path.parent)
        try:
            with open(tmp, "w") as f:
                json.dump(data, f, indent=2)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)

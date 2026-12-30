import json
import os
import threading
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STATE_LOCK = threading.RLock()


class StateFileError(Exception):
    pass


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
        try:
            with open(tmp, "w") as f:
                json.dump(data, f, indent=2)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)

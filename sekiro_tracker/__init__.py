import json
import os
import threading
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STATE_LOCK = threading.RLock()


def save_json(path: Path, data) -> None:
    tmp = path.with_suffix(".tmp")
    with STATE_LOCK:
        try:
            with open(tmp, "w") as f:
                json.dump(data, f, indent=2)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)

import json
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def save_json(path: Path, data) -> None:
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)

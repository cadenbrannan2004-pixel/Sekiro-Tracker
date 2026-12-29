
import html
import json
import re
from pathlib import Path

from . import PROJECT_ROOT, STATE_LOCK, save_json
from .save_reader import default_save_path

SETTINGS_PATH = PROJECT_ROOT / "settings.json"

CHOICES = {
    "theme": ("light", "dark"),
    "petals": ("on", "off"),
    "hideCollected": ("on", "off"),
    "newHighlight": ("seen", "1m", "5m", "off"),
    "refresh": ("1", "3", "5", "10"),
    "videos": ("inline", "youtube"),
}
SECTIONS = ("bosses", "beads", "gourds", "tools", "materials", "endings")
DEFAULT_REFRESH_SECONDS = 3


def load() -> dict:
    try:
        with STATE_LOCK, open(SETTINGS_PATH) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def reset() -> None:
    with STATE_LOCK:
        SETTINGS_PATH.unlink(missing_ok=True)


def update(payload: dict) -> str | None:
    path = payload.get("savePath")
    if "savePath" in payload:
        if not isinstance(path, str):
            return "expected savePath to be a string"
        path = path.strip().strip('"')
        if path and not Path(path).is_file():
            return f"No file found at {path}"

    with STATE_LOCK:
        settings = load()
        if path:
            settings["savePath"] = path
        elif "savePath" in payload:
            settings.pop("savePath", None)

        for key, allowed in CHOICES.items():
            if payload.get(key) in allowed:
                settings[key] = payload[key]
        if isinstance(payload.get("selectedSlot"), str):
            settings["selectedSlot"] = payload["selectedSlot"][:8]
        if isinstance(payload.get("hiddenSections"), list):
            settings["hiddenSections"] = [s for s in SECTIONS if s in payload["hiddenSections"]]

        save_json(SETTINGS_PATH, settings)
    return None


def html_attrs(settings: dict) -> str:
    values = {key: settings[key] for key, allowed in CHOICES.items() if settings.get(key) in allowed}
    if isinstance(settings.get("hiddenSections"), list):
        values["hiddenSections"] = " ".join(s for s in SECTIONS if s in settings["hiddenSections"])
    if isinstance(settings.get("selectedSlot"), str):
        values["selectedSlot"] = settings["selectedSlot"]

    attrs = ""
    for key, value in values.items():
        name = re.sub(r"[A-Z]", lambda m: "-" + m.group().lower(), key)
        attrs += f' data-{name}="{html.escape(value)}"'
    return attrs


def save_path() -> Path | None:
    custom = load().get("savePath")
    return Path(custom) if isinstance(custom, str) and custom else default_save_path()


def refresh_seconds() -> int:
    value = load().get("refresh")
    return int(value) if value in CHOICES["refresh"] else DEFAULT_REFRESH_SECONDS

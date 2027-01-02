
import html
import re
from pathlib import Path

from . import PROJECT_ROOT, STATE_LOCK, StateFileError, load_json, save_json
from .save_reader import default_save_path, is_sekiro_save

SETTINGS_PATH = PROJECT_ROOT / "settings.json"

CHOICES = {
    "theme": ("light", "dark"),
    "textSize": ("90", "100", "115", "130"),
    "hideCollected": ("on", "off"),
    "newHighlight": ("seen", "1m", "5m", "off"),
    "refresh": ("1", "3", "5", "10"),
    "videos": ("inline", "youtube"),
    "openOn": ("run", "last"),
    "sidebar": ("open", "closed"),
    "keepOnTop": ("on", "off"),
}
SECTIONS = ("run", "bosses", "beads", "gourds", "tools", "materials", "farming", "endings")
DEFAULT_REFRESH_SECONDS = 3
CHOICES["lastPage"] = (*SECTIONS, "achievements")


def load() -> dict:
    try:
        return load_json(SETTINGS_PATH, {})
    except StateFileError:
        return {}


def reset() -> None:
    with STATE_LOCK:
        SETTINGS_PATH.unlink(missing_ok=True)


def save_window(place: dict) -> None:
    with STATE_LOCK:
        save_json(SETTINGS_PATH, {**load_json(SETTINGS_PATH, {}), "window": place})


def update(payload: dict) -> str | None:
    path = payload.get("savePath")
    if "savePath" in payload:
        if not isinstance(path, str):
            return "expected savePath to be a string"
        path = path.strip().strip('"')
        if path and not Path(path).is_file():
            return "That file couldn't be found"
        if path and not is_sekiro_save(Path(path)):
            return "That file isn't a Sekiro save the tracker can read"

    with STATE_LOCK:
        try:
            settings = load_json(SETTINGS_PATH, {})
        except StateFileError as exc:
            raise StateFileError(f"{exc}. If this keeps happening, use Reset all settings") from exc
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


def valid_values(settings: dict) -> dict:
    values = {key: settings[key] for key, allowed in CHOICES.items() if settings.get(key) in allowed}
    if isinstance(settings.get("hiddenSections"), list):
        values["hiddenSections"] = [s for s in SECTIONS if s in settings["hiddenSections"]]
    if isinstance(settings.get("selectedSlot"), str):
        values["selectedSlot"] = settings["selectedSlot"]
    return values


def check_backup(saved: dict) -> dict:
    values = valid_values(saved)
    lists = {"hiddenSections", "selectedSlot"}
    if any(key in saved and key not in values for key in {*CHOICES, *lists}):
        raise StateFileError("the settings have the wrong shape")
    return values


def with_backup(saved: dict) -> dict:
    return {key: value for key, value in load().items() if key in ("savePath", "window")} | saved


def html_attrs(settings: dict) -> str:
    values = valid_values(settings)
    if "hiddenSections" in values:
        values["hiddenSections"] = " ".join(values["hiddenSections"])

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

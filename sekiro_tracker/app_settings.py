
import html
import re
from pathlib import Path

from . import PROJECT_ROOT, STATE_LOCK, StateFileError, identical, load_json, refuse_if_unfinished, save_json
from .save_reader import NUM_SLOTS, default_save_path, is_sekiro_save

SETTINGS_PATH = PROJECT_ROOT / "settings.json"
PLACES = ("savePath", "window")
SLOTS = tuple(str(slot) for slot in range(NUM_SLOTS))

CHOICES = {
    "theme": ("light", "dark"),
    "textSize": ("90", "100", "115", "130"),
    "hideCollected": ("on", "off"),
    "compact": ("on", "off"),
    "newHighlight": ("seen", "1m", "5m", "off"),
    "pickupMessage": ("on", "off"),
    "pickupSound": ("on", "off"),
    "refresh": ("1", "3", "5", "10"),
    "videos": ("inline", "youtube"),
    "hideSpoilers": ("on", "off"),
    "openOn": ("run", "last"),
    "sidebar": ("open", "closed"),
    "keepOnTop": ("on", "off"),
}
SECTIONS = ("run", "bosses", "beads", "gourds", "tools", "skills", "materials", "farming", "endings")
DEFAULT_REFRESH_SECONDS = 3
PAGES = (*SECTIONS, "achievements")
CHOICES["lastPage"] = PAGES


def load() -> dict:
    try:
        return load_json(SETTINGS_PATH, {})
    except StateFileError:
        return {}


def reset() -> None:
    with STATE_LOCK:
        refuse_if_unfinished(SETTINGS_PATH.parent)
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
        if payload.get("selectedSlot") in SLOTS:
            settings["selectedSlot"] = payload["selectedSlot"]
        if isinstance(payload.get("hiddenSections"), list):
            settings["hiddenSections"] = [s for s in SECTIONS if s in payload["hiddenSections"]]
        if isinstance(payload.get("pageOrder"), list):
            settings["pageOrder"] = known_pages(payload["pageOrder"])

        save_json(SETTINGS_PATH, settings)
    return None


def known_pages(names: list) -> list[str]:
    return list(dict.fromkeys(name for name in names if name in PAGES))


def valid_values(settings: dict) -> dict:
    values = {key: settings[key] for key, allowed in CHOICES.items() if settings.get(key) in allowed}
    if isinstance(settings.get("hiddenSections"), list):
        values["hiddenSections"] = [s for s in SECTIONS if s in settings["hiddenSections"]]
    if isinstance(settings.get("pageOrder"), list):
        values["pageOrder"] = known_pages(settings["pageOrder"])
    if isinstance(settings.get("selectedSlot"), str):
        if settings["selectedSlot"] in SLOTS:
            values["selectedSlot"] = settings["selectedSlot"]
    return values


def check_backup(saved: dict) -> dict:
    if not identical(saved, valid_values(saved)):
        raise StateFileError("the settings have the wrong shape")
    return saved


def with_backup(saved: dict) -> dict:
    return {key: value for key, value in load().items() if key in PLACES} | saved


def html_attrs(settings: dict) -> str:
    values = valid_values(settings)
    for key in ("hiddenSections", "pageOrder"):
        if key in values:
            values[key] = " ".join(values[key])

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


import os
import secrets
import threading
import time
from dataclasses import asdict
from pathlib import Path

from . import PROJECT_ROOT, STATE_LOCK, UNFINISHED, UNFINISHED_NAME, StateFileError, load_json
from flask import Flask, Response, jsonify, request, send_file, send_from_directory

from . import app_settings, backup, characters, save_picker, updater
from .achievement_catalog import get_achievement_list
from .boss_map import get_account_bosses
from .endings import ENDINGS, completed_endings
from .farming_map import get_farming
from .save_reader import default_save_folder, default_save_path, may_be_active, save_owner_steam_id64
from .steam_achievements import read_achievements
from .tracker import SNAPSHOT_FORMAT, problem_with, read_again, was_read

APP_ROOT = PROJECT_ROOT
STATE_PATH = APP_ROOT / "achievement_state.json"
WEB_DIR = APP_ROOT / "web"
TOKEN = secrets.token_urlsafe(32)

app = Flask(__name__, static_folder=None)


class EndingCompleted(Exception):
    def __init__(self, ending: str) -> None:
        self.ending = ending


@app.before_request
def only_this_page():
    allowed = request.host.partition(":")[0] in ("127.0.0.1", "localhost")
    if request.method == "POST":
        token = request.headers.get("X-Tracker-Token", "")
        allowed = (allowed and request.mimetype == "application/json"
                   and request.headers.get("Origin") == f"http://{request.host}"
                   and secrets.compare_digest(token.encode(), TOKEN.encode()))
    if not allowed:
        return jsonify({"error": "The tracker didn't recognize this page. Restart the tracker and try again"}), 403


@app.errorhandler(StateFileError)
def state_file_error(exc):
    return jsonify({"error": str(exc)}), 500


@app.errorhandler(characters.ChangedError)
def character_changed(exc):
    return jsonify({"error": str(exc)}), 409


@app.errorhandler(EndingCompleted)
def ending_completed(exc):
    return jsonify({
        "error": "Steam already has this ending, so its steps are locked",
        "completed": exc.ending,
    }), 409


@app.errorhandler(OSError)
def file_error(exc):
    return jsonify({"error": "The tracker couldn't read or save one of its files"}), 500


@app.route("/")
def index():
    recovery = backup.recovery()["recovery"]
    attrs = app_settings.html_attrs(app_settings.load())
    page = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    page = page.replace('<html lang="en">', f'<html lang="en" data-version="{updater.VERSION}" data-token="{TOKEN}" data-recovery="{recovery}"{attrs}>', 1)
    headers = {"Cache-Control": "no-store", "X-Frame-Options": "DENY"}
    return Response(page, mimetype="text/html", headers=headers)


def keep_on_top(on: bool) -> None:
    pass


def data_replaced() -> None:
    read_again.set()
    keep_on_top(app_settings.load().get("keepOnTop") == "on")


backup.on_change = data_replaced


@app.route("/api/settings", methods=["GET"])
def api_settings_get():
    settings = app_settings.load()
    detected = default_save_path()
    return jsonify({
        "savePath": settings.get("savePath", ""),
        "settings": app_settings.valid_values(settings),
        "detectedSavePath": str(detected) if detected else "",
        "canPickSave": save_picker.available(),
        "canUndoRestore": backup.can_undo(STATE_PATH.parent),
    })


@app.route("/api/save-picker", methods=["GET"])
def api_save_picker_get():
    return jsonify(save_picker.status())


@app.route("/api/save-picker", methods=["POST"])
def api_save_picker_post():
    if not save_picker.available():
        return jsonify({"error": "Open the tracker's own window to choose a file"}), 409
    return jsonify(save_picker.start())


@app.route("/api/backup", methods=["POST"])
def api_backup_post():
    payload = request.get_json(force=True, silent=True) or {}
    folder = STATE_PATH.parent
    work = {"save": backup.back_up, "choose": backup.choose}.get(str(payload.get("step")))
    page = payload.get("recovery")
    if work is None or type(page) is not int:
        return jsonify({"error": "expected {step: save or choose, recovery: <number>}"}), 400
    if not save_picker.available():
        return jsonify({"error": "Open the tracker's own window to choose a file"}), 409
    return jsonify(save_picker.start(lambda window: work(folder, window, page)))


@app.route("/api/restore", methods=["POST"])
def api_restore_post():
    payload = request.get_json(force=True, silent=True) or {}
    change = {"restore": backup.restore, "undo": backup.undo_restore}.get(str(payload.get("step")))
    page = payload.get("recovery")
    if change is None or type(page) is not int:
        return jsonify({"error": "expected {step: restore or undo, recovery: <number>}"}), 400
    change(STATE_PATH.parent, page)
    return jsonify({"ok": True})


@app.route("/api/settings", methods=["POST"])
def api_settings_post():
    payload = request.get_json(force=True, silent=True) or {}
    error = app_settings.update(payload)
    if error:
        return jsonify({"error": error}), 400
    if payload.get("keepOnTop") in ("on", "off"):
        keep_on_top(payload["keepOnTop"] == "on")
    return jsonify({"ok": True})


@app.route("/api/settings/reset", methods=["POST"])
def api_settings_reset():
    app_settings.reset()
    keep_on_top(False)
    return jsonify({"ok": True})


RECHECK_SECONDS = 60
_checking = threading.Lock()
_update_lock = threading.Lock()
_installing = threading.Lock()
_update = {"status": "source"}
_checked_at = None


def _shown_update(update: dict) -> dict:
    return {
        "current": updater.VERSION,
        "status": update["status"],
        "latest": update.get("version"),
        "page": update.get("page"),
        "fix": update.get("fix"),
    }


@app.route("/api/update", methods=["GET"])
def api_update_get():
    global _update, _checked_at
    with _checking:
        recent = _checked_at is not None and time.monotonic() - _checked_at < RECHECK_SECONDS
        found = None if recent or _installing.locked() else updater.check()
        with _update_lock:
            if found is None or _installing.locked():
                shown = _update
            else:
                shown = found
                if found["status"] != "failed":
                    _update, _checked_at = found, time.monotonic()
    return jsonify(_shown_update(shown))


@app.route("/api/update", methods=["POST"])
def api_update_post():
    global _update
    payload = request.get_json(force=True, silent=True) or {}
    with _update_lock:
        update = _update
        if update["status"] != "available" or payload.get("version") != update["version"]:
            return jsonify({"error": "That version isn't the latest. Check for updates again"}), 409
        if not _installing.acquire(blocking=False):
            return jsonify({"error": "The update is already being installed"}), 409
    try:
        updater.install(update)
    except updater.AlreadyRunning as exc:
        _installing.release()
        return jsonify({"error": str(exc)}), 409
    except updater.RollbackFailed as exc:
        with _update_lock:
            _update = update | {"status": "stuck", "fix": exc.fix}
        return jsonify(_shown_update(_update)), 500
    except Exception as exc:
        _installing.release()
        reason = isinstance(exc, OSError) and exc.strerror or exc
        return jsonify({"error": f"The update didn't work, so you're still on v{updater.VERSION}. {reason}"}), 500
    threading.Timer(0.5, os._exit, [0]).start()
    return jsonify({"ok": True})


@app.route("/licenses.txt")
def licenses():
    bundled = WEB_DIR / "licenses.txt"
    return send_file(bundled if bundled.exists() else PROJECT_ROOT / "THIRD_PARTY_NOTICES.txt")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(WEB_DIR, filename)


def _is_located(save_path) -> bool:
    return save_path is not None and os.path.exists(save_path)


def _load_snapshot() -> dict:
    state = load_json(STATE_PATH, {})
    if state.get("format") != SNAPSHOT_FORMAT:
        return {}
    slots, account = state.get("slots"), state.get("account")
    if not (isinstance(slots, dict)
            and all(isinstance(slot, dict) and isinstance(slot.get("stats", {}), dict)
                    and isinstance(slot.get("report", {}), dict) for slot in slots.values())
            and (account is None or isinstance(account, str) and account.isdecimal())):
        raise StateFileError("the saved progress has the wrong shape")
    return state


def _is_from(state: dict, save_path) -> bool:
    source = state.get("source")
    if save_path is not None:
        return source == str(save_path) and (_is_located(save_path) or was_read(source))
    folder = default_save_folder()
    return (was_read(source) and may_be_active(state.get("account"))
            and folder is not None and Path(source).is_relative_to(folder))


def _read_snapshot(save_path) -> dict:
    try:
        state = _load_snapshot()
    except StateFileError as exc:
        if _is_located(save_path) and was_read(str(save_path)) and not problem_with(save_path):
            raise StateFileError("The tracker can't read its saved progress. Restart the tracker") from exc
        state = {}
    return state if _is_from(state, save_path) else {"waiting": save_path is not None, "slots": {}}


def _save_problem(state: dict, save_path) -> str:
    if not _is_located(save_path) and not was_read(state.get("source")):
        return "missing"
    return problem_with(save_path)


def _editable_snapshot() -> dict:
    save_path = app_settings.save_path()
    if not _is_located(save_path):
        raise characters.ChangedError("Your save file wasn't found, so nothing can be changed")
    state = _read_snapshot(save_path)
    if not state.get("slots"):
        raise characters.ChangedError("The tracker hasn't read this save yet")
    if state.get("characters_error"):
        raise StateFileError(state["characters_error"])
    return state


def _account_achievements(state: dict, save_path) -> dict[str, bool | None] | None:
    if "account" in state:
        steam_id = int(state["account"] or 0)
    else:
        steam_id = save_owner_steam_id64(save_path) if save_path else None
    return read_achievements(steam_id) if steam_id else None


@app.route("/api/state")
def api_state():
    save_path = app_settings.save_path()
    state = _read_snapshot(save_path)
    achievements = _account_achievements(state, save_path)
    achievement_list = get_achievement_list(achievements)

    state["save_problem"] = _save_problem(state, save_path)
    state["can_edit"] = _is_located(save_path)
    state.pop("source", None)
    state.pop("format", None)
    account = state.pop("account", None)
    error = state.pop("characters_error", "")
    slots = state.get("slots", {})
    unfinished = STATE_PATH.parent / UNFINISHED_NAME
    if unfinished.exists():
        backup.owns(STATE_PATH.parent)
    state |= characters.show(STATE_PATH.parent, account, slots)
    with STATE_LOCK:
        if unfinished.exists():
            error = UNFINISHED
    state |= {"notice": backup.take_notice()} | backup.recovery()
    if error:
        state |= {"characters": {}, "characters_error": error}
    state["achievements"] = achievement_list
    state["endings_completed"] = completed_endings(achievements)
    kills = [slot.get("report", {}).get("boss_kills", {}) for slot in slots.values()]
    state["bosses"] = get_account_bosses(achievements, kills)
    for slot in slots.values():
        slot.get("stats", {}).pop("steam_id", None)
    return jsonify(state)


def _edit_character(state: dict, payload: dict, change) -> None:
    if payload["slot"] not in state["slots"]:
        raise characters.ChangedError("The character in this slot changed")
    characters.edit(STATE_PATH.parent, state.get("account"), payload["slot"], payload["character"], change)


def _names_character(payload: dict) -> bool:
    return isinstance(payload.get("slot"), str) and isinstance(payload.get("character"), str)


@app.route("/api/slot-names", methods=["POST"])
def api_slot_names_post():
    payload = request.get_json(force=True, silent=True) or {}
    name = payload.get("name")
    if not _names_character(payload) or not isinstance(name, str):
        return jsonify({"error": "expected {slot, character, name: <string>}"}), 400

    name = name.strip()[:characters.MAX_NAME_LENGTH]
    _edit_character(_editable_snapshot(), payload, characters.rename(name))
    return jsonify({"ok": True, "name": name})


@app.route("/api/characters", methods=["POST"])
def api_characters_post():
    payload = request.get_json(force=True, silent=True) or {}
    change = characters.ANSWERS.get(str(payload.get("answer")))
    if not _names_character(payload) or change is None:
        return jsonify({"error": "expected {slot, character, answer: same, new or undo}"}), 400
    _edit_character(_editable_snapshot(), payload, change)
    return jsonify({"ok": True})


@app.route("/api/characters/notice", methods=["POST"])
def api_characters_notice_post():
    characters.dismiss_notice(STATE_PATH.parent, _editable_snapshot().get("account"))
    return jsonify({"ok": True})


@app.route("/api/farming", methods=["GET"])
def api_farming():
    return jsonify(get_farming())


@app.route("/api/endings", methods=["GET"])
def api_endings_get():
    return jsonify({
        "endings": [
            {
                "id": ending.id,
                "name": ending.name,
                "video": ending.video,
                "warning": asdict(ending.warning),
                "requirements": [
                    {"id": req.id, "text": req.text}
                    for req in ending.requirements
                ],
            }
            for ending in ENDINGS
        ]
    })


@app.route("/api/endings", methods=["POST"])
def api_endings_post():
    payload = request.get_json(force=True, silent=True) or {}
    req_id = payload.get("id")
    checked_value = payload.get("checked")

    ending_of = {req.id: ending.id for ending in ENDINGS for req in ending.requirements}
    if not _names_character(payload) or req_id not in ending_of or not isinstance(checked_value, bool):
        return jsonify({"error": "expected {slot, character, id: <known requirement id>, checked: <bool>}"}), 400

    state = _editable_snapshot()
    completed = completed_endings(_account_achievements(state, None))
    tick = characters.tick(req_id, checked_value)

    def change(character: dict) -> None:
        if ending_of[req_id] in completed:
            raise EndingCompleted(ending_of[req_id])
        tick(character)

    _edit_character(state, payload, change)
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(debug=True, port=5000)

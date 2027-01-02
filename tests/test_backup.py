import json
import os
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path

import pytest
from flask.testing import FlaskClient

from sekiro_tracker import (
    StateFileError,
    account_materials,
    app_settings,
    backup,
    characters,
    server,
    tracker,
)

ME, OTHER = "76561197960265729", "76561197960265730"
FILES = ("characters.json", "account_materials.json", "account_materials.backup.json")


def character(name: str, **changes: object) -> dict:
    content = {"name": name, "endings": {"shura_side": True}, "owed": []}
    return content | {"id": name, "play_time": 500, "previous": []} | changes


def totals(count: int) -> dict:
    return {
        "Lapis Lazuli": {"total": count, "at_least": False, "places": {"1": count}, "slots": {}}
    }


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setattr(server, "STATE_PATH", data / "achievement_state.json")
    monkeypatch.setattr(app_settings, "SETTINGS_PATH", data / "settings.json")
    monkeypatch.setattr(backup, "_chosen", None)
    write(data, "Wolf", 5, {"theme": "dark", "savePath": "here", "window": {"x": 1}})
    return data


def write(folder: Path, name: str, count: int, settings: dict, account: str = ME) -> None:
    accounts = {account: {"slots": {"0": character(name)}}}
    record = {"version": characters.VERSION, "claimed": True, "accounts": accounts}
    (folder / "characters.json").write_text(json.dumps(record))
    for file in FILES[1:]:
        (folder / file).write_text(json.dumps({account: totals(count)}))
    (folder / "settings.json").write_text(json.dumps(settings))


def contents(folder: Path) -> dict[str, bytes]:
    return {
        path.name: path.read_bytes() for path in folder.iterdir() if path.name != backup.UNDO_NAME
    }


def names(folder: Path) -> dict[str, str]:
    accounts = json.loads((folder / "characters.json").read_text())["accounts"]
    return {id: account["slots"]["0"]["name"] for id, account in accounts.items()}


def saved_file(folder: Path) -> Path:
    path = folder.parent / "my backup.json"
    assert backup.write(folder, path, backup.collect(folder)) is None
    return path


def restore(folder: Path, path: Path) -> None:
    backup._chosen = backup.read(path)
    backup.restore(folder)


def test_a_backup_brings_everything_back_and_can_be_undone(folder: Path) -> None:
    path = saved_file(folder)
    assert "here" not in path.read_text() and "window" not in path.read_text()
    write(folder, "Someone", 9, {"theme": "light", "refresh": "1", "savePath": "there"})
    before = contents(folder)
    restore(folder, path)
    assert names(folder) == {ME: "Wolf"}
    assert app_settings.load() == {"theme": "dark", "savePath": "there"}
    for file in FILES[1:]:
        assert json.loads((folder / file).read_text())[ME]["Lapis Lazuli"]["total"] == 9
    assert backup.can_undo(folder)
    backup.undo_restore(folder)
    after = contents(folder)
    assert json.loads(after.pop("settings.json")) == json.loads(before.pop("settings.json"))
    assert after == before
    assert not backup.can_undo(folder)


def test_an_old_total_is_raised_and_other_accounts_are_left_alone(folder: Path) -> None:
    path = saved_file(folder)
    write(folder, "Other", 2, {}, account=OTHER)
    restore(folder, path)
    assert names(folder) == {ME: "Wolf", OTHER: "Other"}
    record = json.loads((folder / FILES[1]).read_text())
    counts = {account: rows["Lapis Lazuli"]["total"] for account, rows in record.items()}
    assert counts == {ME: 5, OTHER: 2}


def test_undo_keeps_the_save_location_and_window_chosen_since(folder: Path) -> None:
    restore(folder, saved_file(folder))
    settings = app_settings.load() | {"savePath": "new", "window": {"x": 2}}
    (folder / "settings.json").write_text(json.dumps(settings))
    backup.undo_restore(folder)
    assert app_settings.load() == {"theme": "dark", "savePath": "new", "window": {"x": 2}}


def test_a_restored_character_gets_a_new_id_and_no_old_files(folder: Path) -> None:
    (folder / "slot_names.json").write_text('{"0": "Old name"}')
    record = json.loads((folder / "characters.json").read_text())
    record["accounts"][ME]["slots"]["0"] |= {"owed": ["slot_names.json"]}
    (folder / "characters.json").write_text(json.dumps(record))
    path = saved_file(folder)
    (folder / "characters.json").unlink()
    restore(folder, path)
    characters.update(folder, ME, {"0": {"stats": {"play_time": 600}}})
    shown = characters.show(folder, ME, {"0": {}})["characters"]["0"]
    assert shown["name"] == "Wolf" and shown["id"] != "Wolf"


def test_a_damaged_list_can_be_replaced_and_brought_back(folder: Path) -> None:
    path = saved_file(folder)
    (folder / "characters.json").write_bytes(b"\xff{broken")
    restore(folder, path)
    assert names(folder) == {ME: "Wolf"}
    backup.undo_restore(folder)
    assert (folder / "characters.json").read_bytes() == b"\xff{broken"


def set_at(*keys: str, value: object) -> Callable[[dict], None]:
    def change(data: dict) -> None:
        for key in keys[:-1]:
            data = data[key]
        data[keys[-1]] = value

    return change


SLOT = ("characters", "accounts", ME, "slots", "0")
LAPIS = ("totals", ME, "Lapis Lazuli")


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (set_at("app", value="Another app"), "isn't a Sekiro Tracker backup"),
        (set_at("format", value=2), "newer version"),
        (set_at("characters", "version", value=99), "newer version"),
        (set_at("format", value="1"), "damaged"),
        (set_at("format", value=0), "damaged"),
        (set_at("characters", value=[]), "damaged"),
        (set_at("totals", value=None), "damaged"),
        (set_at(*SLOT, "name", value=5), "damaged"),
        (set_at(*SLOT, "name", value="x" * 33), "damaged"),
        (set_at(*SLOT, "ask", value="yes"), "damaged"),
        (set_at(*SLOT, "endings", value={"shura_side": 1}), "damaged"),
        (set_at(*SLOT, "play_time", value=-1), "damaged"),
        (set_at(*SLOT, "previous", value=[1]), "damaged"),
        (set_at("characters", "accounts", ME, "slots", "99", value=character("a")), "damaged"),
        (set_at("characters", "accounts", "me", value={"slots": {}}), "damaged"),
        (set_at("totals", "me", value={}), "damaged"),
        (set_at(*LAPIS, "total", value=-1), "damaged"),
        (set_at(*LAPIS, "total", value=10**12), "damaged"),
        (set_at(*LAPIS, "total", value=1.5), "damaged"),
        (set_at(*LAPIS, "places", value={"1": "many"}), "damaged"),
        (set_at("settings", "theme", value="pink"), "damaged"),
        (set_at("settings", "hiddenSections", value="beads"), "damaged"),
    ],
)
def test_a_wrong_backup_is_refused_before_anything_changes(
    folder: Path, change: Callable[[dict], None], message: str
) -> None:
    data = deepcopy(backup.collect(folder))
    change(data)
    path = folder.parent / "wrong.json"
    path.write_text(json.dumps(data))
    before = contents(folder)
    with pytest.raises(StateFileError, match=message) as refused:
        backup.read(path)
    assert str(refused.value).endswith("Nothing was changed")
    with pytest.raises(StateFileError, match="Choose the backup again"):
        backup.restore(folder)
    assert contents(folder) == before and not backup.can_undo(folder)


@pytest.mark.parametrize(
    "content", [b"", b"[]", b"\xff\xfe", b"[" * 100_000, b" " * (backup.MAX_BYTES + 1)]
)
def test_a_file_that_is_not_a_backup_is_refused(folder: Path, content: bytes) -> None:
    path = folder.parent / "wrong.json"
    path.write_bytes(content)
    with pytest.raises(StateFileError, match="isn't a Sekiro Tracker backup"):
        backup.read(path)


def fail_on(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    real = backup.save_json

    def save(path: Path, data: object) -> None:
        if path.name == name:
            raise OSError("disk full")
        real(path, data)

    monkeypatch.setattr(backup, "save_json", save)


def test_nothing_is_restored_without_a_copy(folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = saved_file(folder)
    write(folder, "Someone", 9, {})
    before = contents(folder)
    fail_on(monkeypatch, backup.UNDO_NAME)
    with pytest.raises(StateFileError, match="couldn't be copied first. Nothing was changed"):
        restore(folder, path)
    assert contents(folder) == before


@pytest.mark.parametrize("name", [*FILES, "settings.json"])
def test_a_restore_that_fails_partway_puts_everything_back(
    folder: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    path = saved_file(folder)
    restore(folder, path)
    older_undo = (folder / backup.UNDO_NAME).read_bytes()
    write(folder, "Someone", 9, {})
    before = contents(folder)
    fail_on(monkeypatch, name)
    with pytest.raises(StateFileError, match="didn't work. Nothing was changed"):
        restore(folder, path)
    assert contents(folder) == before
    assert (folder / backup.UNDO_NAME).read_bytes() == older_undo


def test_if_putting_back_fails_too_the_copy_is_kept(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = saved_file(folder)
    write(folder, "Someone", 9, {})
    before = contents(folder)
    with monkeypatch.context() as broken:
        fail_on(broken, "settings.json")
        broken.setattr(backup, "_write", lambda *_: (_ for _ in ()).throw(OSError()))
        with pytest.raises(StateFileError, match="Use Undo restore"):
            restore(folder, path)
    backup.undo_restore(folder)
    assert contents(folder) == before


@pytest.mark.parametrize("name", ["S0000.sl2", "backup", "backup.txt"])
def test_only_json_files_are_written(folder: Path, name: str) -> None:
    path = folder.parent / name
    path.write_bytes(b"game save")
    assert backup.write(folder, path, {}) is None
    assert path.read_bytes() == b"game save"
    assert path.with_name(f"{name}.json").read_text() == "{}"
    assert "already exists" in (backup.write(folder, path, {}) or "")


def test_the_trackers_own_files_are_never_written_over(folder: Path) -> None:
    before = contents(folder)
    for name in (*FILES, "settings.json"):
        assert backup.write(folder, folder / name, {}) is not None
    assert contents(folder) == before


def test_a_folder_that_cannot_be_used_is_explained(folder: Path) -> None:
    gone = folder.parent / "gone" / "backup.json"
    assert "couldn't be saved there" in (backup.write(folder, gone, {}) or "")
    assert not any(name.endswith(".tmp") for name in os.listdir(folder.parent))


def test_the_page_can_restore_and_undo(folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    client: FlaskClient = server.app.test_client()
    on_top: list[bool] = []
    monkeypatch.setattr(server, "keep_on_top", on_top.append)
    (folder / "settings.json").write_text('{"keepOnTop": "on"}')
    path = saved_file(folder)
    (folder / "settings.json").write_text("{}")
    assert client.post("/api/restore", json={"step": "restore"}).status_code == 500
    backup._chosen = backup.read(path)
    tracker.read_again.clear()
    assert client.post("/api/restore", json={"step": "restore"}).status_code == 200
    assert tracker.read_again.is_set()
    assert client.get("/api/settings").get_json()["canUndoRestore"] is True
    assert client.post("/api/restore", json={"step": "undo"}).status_code == 200
    assert client.get("/api/settings").get_json()["canUndoRestore"] is False
    assert on_top == [True, False]
    assert client.post("/api/restore", json={}).status_code == 400
    assert client.post("/api/backup", json={"step": "save"}).status_code == 409
    tracker.read_again.clear()


def test_a_backup_file_with_both_total_files_damaged_is_not_made(folder: Path) -> None:
    for file in FILES[1:]:
        (folder / file).write_text("{")
    with pytest.raises(StateFileError, match=account_materials.FILE_NAME):
        backup.collect(folder)

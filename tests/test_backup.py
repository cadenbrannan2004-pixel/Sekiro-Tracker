import json
import os
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path

import pytest
from flask.testing import FlaskClient

from sekiro_tracker import (
    UNFINISHED_NAME,
    StateFileError,
    account_materials,
    app_settings,
    backup,
    characters,
    save_json,
    server,
    tracker,
)

WOLF, NEWCOMER = "0123456789abcdef", "fedcba9876543210"
ME, OTHER = "76561197960265729", "76561197960265730"
LAPIS_PLACE = next(iter(account_materials.PLACES["Lapis Lazuli"]))
FILES = ("characters.json", "account_materials.json", "account_materials.backup.json")


def character(name: str, **changes: object) -> dict:
    content = {"name": name, "endings": {"shura_trigger": True}, "owed": []}
    return (
        content
        | {"id": name.encode().hex().ljust(16, "0")[:16], "play_time": 500, "previous": []}
        | changes
    )


def totals(count: int) -> dict:
    return {
        "Lapis Lazuli": {"total": count, "at_least": False, "places": {LAPIS_PLACE: 1}, "slots": {}}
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


def write(
    folder: Path, name: str, count: int, settings: dict, account: str = ME, id: str = WOLF
) -> None:
    accounts = {account: {"slots": {"0": character(name, id=id)}}}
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


def slot(folder: Path, number: str = "0") -> dict:
    return json.loads((folder / "characters.json").read_text())["accounts"][ME]["slots"][number]


def shown(folder: Path) -> dict:
    return characters.show(folder, ME, {"0": {}})["characters"]["0"]


def answer(folder: Path, what: str) -> dict:
    characters.edit(folder, ME, "0", slot(folder)["id"], characters.ANSWERS[what])
    return shown(folder)


def test_the_same_character_is_restored_without_a_question(folder: Path) -> None:
    path = saved_file(folder)
    characters.edit(folder, ME, "0", WOLF, characters.rename("Renamed"))
    restore(folder, path)
    assert shown(folder) == {"id": WOLF, "name": "Wolf", "endings": ["shura_trigger"]}


@pytest.mark.parametrize("times", [1, 2])
@pytest.mark.parametrize("has_data", [True, False])
@pytest.mark.parametrize("what", ["same", "new"])
def test_a_new_character_in_the_slot_is_asked_about(
    folder: Path, what: str, has_data: bool, times: int
) -> None:
    path = saved_file(folder)
    write(folder, "Newcomer" if has_data else "", 1, {}, id=NEWCOMER)
    if not has_data:
        characters.edit(folder, ME, "0", NEWCOMER, characters.tick("shura_trigger", False))
    for _ in range(times):
        restore(folder, path)
    asked = shown(folder)
    assert (asked["name"], asked["endings"]) == ("", [])
    assert asked["ask"]["name"] == "Wolf"
    if times == 1:
        assert asked["ask"].get("instead") == (
            {"name": "Newcomer", "ticks": 1} if has_data else None
        )
    with pytest.raises(characters.ChangedError):
        characters.edit(folder, ME, "0", asked["id"], characters.rename("x"))
    characters.update(folder, ME, {"0": {"stats": {"play_time": 600}}})
    after = answer(folder, what)
    assert "ask" not in after
    if what == "same":
        assert after["name"] == "Wolf"
    elif times == 1:
        assert after["name"] == ("Newcomer" if has_data else "")
        assert after["previous"]["name"] == "Wolf"
    if times == 1 and has_data and what == "same":
        assert after["previous"]["name"] == "Newcomer"


def test_a_second_restore_never_answers_the_question(folder: Path) -> None:
    path = saved_file(folder)
    write(folder, "Newcomer", 1, {}, id=NEWCOMER)
    restore(folder, path)
    asked = folder.parent / "asked.json"
    assert backup.write(folder, asked, backup.collect(folder)) is None
    for file in (path, asked):
        restore(folder, file)
        assert shown(folder)["ask"]["name"] == "Wolf"


def test_a_new_computer_asks_about_every_character(folder: Path) -> None:
    path = saved_file(folder)
    for file in (*FILES, "settings.json"):
        (folder / file).unlink()
    restore(folder, path)
    assert shown(folder)["ask"] == {"name": "Wolf", "ticks": 1}
    characters.update(folder, ME, {"0": {"stats": {"play_time": 600}}})
    restore(folder, path)
    assert answer(folder, "same")["name"] == "Wolf"


def test_a_slot_used_since_the_backup_is_kept(folder: Path) -> None:
    path = saved_file(folder)
    record = json.loads((folder / "characters.json").read_text())
    record["accounts"][ME]["slots"]["1"] = character("Later")
    (folder / "characters.json").write_text(json.dumps(record))
    restore(folder, path)
    assert slot(folder, "1")["name"] == "Later" and slot(folder)["name"] == "Wolf"


def test_an_unanswered_question_never_gives_old_names_to_a_new_character(folder: Path) -> None:
    path = saved_file(folder)
    write(folder, "Gone", 1, {}, id=NEWCOMER)
    characters.update(folder, ME, {"0": {"stats": {"play_time": 5}}})
    assert shown(folder)["ask"]["name"] == "Gone"
    restore(folder, path)
    after = answer(folder, "new")
    assert after["name"] == ""
    assert "Gone" in [row["name"] for row in slot(folder)["previous"]]


def test_a_slot_that_changes_again_before_the_answer_starts_blank(folder: Path) -> None:
    path = saved_file(folder)
    write(folder, "Newcomer", 1, {}, id=NEWCOMER)
    restore(folder, path)
    characters.update(folder, ME, {"0": {"stats": {"play_time": 5}}})
    assert answer(folder, "new")["name"] == ""
    assert {row["name"] for row in slot(folder)["previous"]} == {"Wolf", "Newcomer"}


def test_old_files_are_never_part_of_a_backup(folder: Path) -> None:
    record = json.loads((folder / "characters.json").read_text())
    record["accounts"][ME]["slots"]["0"]["owed"] = ["slot_names.json"]
    (folder / "characters.json").write_text(json.dumps(record))
    assert "slot_names.json" not in saved_file(folder).read_text()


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
        (set_at("format", value=True), "damaged"),
        (set_at("format", value=1.0), "damaged"),
        (set_at("extra", value=1), "damaged"),
        (set_at("characters", "extra", value=1), "damaged"),
        (set_at("characters", "claimed", value=1), "damaged"),
        (set_at("characters", "version", value=2.0), "damaged"),
        (set_at("characters", "accounts", ME, "extra", value=1), "damaged"),
        (set_at("characters", "accounts", ME, "notice", value=1), "damaged"),
        (set_at(*SLOT, "extra", value=1), "damaged"),
        (set_at(*SLOT, "id", value="../x"), "damaged"),
        (set_at(*SLOT, "empty", value=1), "damaged"),
        (set_at(*SLOT, "owed", value=["slot_names.json"]), "damaged"),
        (set_at(*SLOT, "play_time", value=True), "damaged"),
        (set_at(*SLOT, "endings", value={"unknown": True}), "damaged"),
        (set_at(*SLOT, "instead", value={"name": "a"}), "damaged"),
        (
            set_at(*SLOT, "previous", value=[{"name": "a", "endings": {}, "owed": [], "x": 1}]),
            "damaged",
        ),
        (set_at("totals", ME, "Sugar", value=totals(1)["Lapis Lazuli"]), "damaged"),
        (set_at(*LAPIS, "extra", value=1), "damaged"),
        (set_at(*LAPIS, "at_least", value=0), "damaged"),
        (set_at(*LAPIS, "places", value={"1": 1}), "damaged"),
        (set_at(*LAPIS, "places", value={LAPIS_PLACE: 99}), "damaged"),
        (
            set_at(*LAPIS, "slots", value={"10": {"amount": 1, "play_time": 1, "places": {}}}),
            "damaged",
        ),
        (
            set_at(
                *LAPIS, "slots", value={"1": {"amount": 1, "play_time": 1, "places": {}, "x": 1}}
            ),
            "damaged",
        ),
        (set_at("settings", "selectedSlot", value="999"), "damaged"),
        (set_at("settings", "savePath", value="here"), "damaged"),
        (set_at("settings", "extra", value=1), "damaged"),
        (set_at("settings", "theme", value=True), "damaged"),
        (set_at("settings", "hiddenSections", value=["beads", "beads"]), "damaged"),
        (set_at("settings", "hiddenSections", value=["unknown"]), "damaged"),
        (set_at("format", value=0), "damaged"),
        (set_at("characters", value=[]), "damaged"),
        (set_at("totals", value=None), "damaged"),
        (set_at(*SLOT, "name", value=5), "damaged"),
        (set_at(*SLOT, "name", value="x" * 33), "damaged"),
        (set_at(*SLOT, "ask", value="yes"), "damaged"),
        (set_at(*SLOT, "endings", value={"shura_trigger": 1}), "damaged"),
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


class PowerCut(BaseException):
    pass


class Disk:
    def __init__(
        self, monkeypatch: pytest.MonkeyPatch, step: int, error: type[BaseException], ends: int
    ) -> None:
        self.step, self.error, self.ends, self.count = step, error, ends, 0
        for owner, name in ((os, "fsync"), (os, "replace"), (Path, "unlink")):
            monkeypatch.setattr(owner, name, self._watch(getattr(owner, name)))

    def _watch(self, real: Callable) -> Callable:
        def act(*args, **options):
            at, self.count = self.count, self.count + 1
            if self.step <= at < self.ends:
                raise self.error("the disk failed")
            return real(*args, **options)

        return act


def without_leftovers(folder: Path) -> dict[str, bytes]:
    return {name: data for name, data in contents(folder).items() if not name.endswith(".tmp")}


@pytest.mark.parametrize("failure", ["once", "until restarted", "power cut"])
@pytest.mark.parametrize("what", ["restore", "undo"])
def test_a_failure_at_any_step_never_mixes_old_and_new(
    folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, what: str, failure: str
) -> None:
    path = saved_file(folder)
    restore(folder, path)
    write(folder, "Renamed", 9, {"theme": "light", "savePath": "there"})
    if what == "undo":
        restore(folder, path)
    started = without_leftovers(folder)
    undo_copy = (folder / backup.UNDO_NAME).read_bytes()
    act = (
        (lambda: restore(folder, path))
        if what == "restore"
        else (lambda: backup.undo_restore(folder))
    )
    act()
    finished = without_leftovers(folder)
    assert started != finished
    steps = 0
    while True:
        for file in folder.iterdir():
            file.unlink()
        for name, data in {**started, backup.UNDO_NAME: undo_copy}.items():
            (folder / name).write_bytes(data)
        error = PowerCut if failure == "power cut" else OSError
        with monkeypatch.context() as broken:
            disk = Disk(broken, steps, error, steps + 1 if failure == "once" else 10**6)
            try:
                act()
                failed = False
            except (StateFileError, PowerCut):
                failed = True
            if disk.count <= steps:
                break
            unfinished = (folder / UNFINISHED_NAME).exists()
            if unfinished and failure != "power cut":
                with pytest.raises(StateFileError, match="Restart the tracker"):
                    characters.edit(folder, ME, "0", slot(folder)["id"], characters.rename("x"))
        if failed and not unfinished:
            assert without_leftovers(folder) in (started, finished)
        backup.finish_at_launch(folder)
        after = without_leftovers(folder)
        assert after in (started, finished), steps
        assert not (folder / UNFINISHED_NAME).exists()
        if after == started:
            assert (folder / backup.UNDO_NAME).read_bytes() == undo_copy
        elif what == "restore":
            assert backup.can_undo(folder)
        steps += 1
    assert steps > 8


def test_nothing_is_written_while_a_restore_is_unfinished(folder: Path) -> None:
    client: FlaskClient = server.app.test_client()
    (folder / UNFINISHED_NAME).write_text("broken")
    before = contents(folder)
    assert client.post("/api/settings", json={"theme": "light"}).status_code == 500
    assert client.post("/api/settings/reset", json={}).status_code == 500
    for act in (
        lambda: characters.edit(folder, ME, "0", WOLF, characters.rename("x")),
        lambda: app_settings.save_window({"x": 5}),
        lambda: save_json(folder / "achievement_state.json", {}),
        lambda: restore(folder, saved_file(folder)),
    ):
        with pytest.raises(StateFileError, match="Restart the tracker"):
            act()
    state = client.get("/api/state").get_json()
    assert state["characters"] == {} and "Restart the tracker" in state["characters_error"]
    backup.finish_at_launch(folder)
    assert contents(folder) == before


@pytest.mark.parametrize("link", [False, "hard", "symbolic"])
def test_the_game_save_in_use_is_never_written_over(folder: Path, link: str | bool) -> None:
    save = folder.parent / "custom.json"
    save.write_bytes(b"locked or odd")
    (folder / "settings.json").write_text(json.dumps({"savePath": str(save)}))
    path = save
    if link:
        path = folder.parent / "linked.json"
        try:
            (path.hardlink_to if link == "hard" else path.symlink_to)(save)
        except OSError:
            pytest.skip("this system can't make that link")
    assert "game save" in (backup.write(folder, path, {}) or "")
    assert save.read_bytes() == b"locked or odd"


def test_any_game_save_is_never_written_over(folder: Path) -> None:
    save = folder.parent / "copy.json"
    save.write_bytes(b"BND4 and the rest")
    assert "game save" in (backup.write(folder, save, {}) or "")
    assert save.read_bytes() == b"BND4 and the rest"


def test_a_game_save_that_appears_while_writing_is_kept(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = folder.parent / "late.json"
    monkeypatch.setattr(backup, "_reach_the_disk", lambda _: path.write_bytes(b"BND4"))
    assert "game save" in (backup.write(folder, path, {}) or "")
    assert path.read_bytes() == b"BND4"
    assert not any(name.endswith(".tmp") for name in os.listdir(folder.parent))


def test_an_older_backup_can_be_written_over(folder: Path) -> None:
    path = saved_file(folder)
    (folder / "settings.json").write_text("{}")
    assert saved_file(folder) == path
    assert json.loads(path.read_text())["settings"] == {}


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
    for name in (*FILES, "settings.json", "other.json"):
        assert backup.write(folder, folder / name, {}) is not None
    linked = folder.parent / "linked.json"
    linked.hardlink_to(folder / "characters.json")
    assert backup.write(folder, linked, {}) is not None
    other_name = folder.with_name(folder.name.upper())
    if other_name.exists():
        assert backup.write(folder, other_name / "other.json", {}) is not None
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

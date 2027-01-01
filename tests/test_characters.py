import json
import os
import struct
from pathlib import Path
from typing import Any

import pytest
from flask.testing import FlaskClient
from save_layout import SLOT_SIZE, blank_slot

from sekiro_tracker import StateFileError, characters, server, tracker
from sekiro_tracker.achievement_catalog import ACHIEVEMENTS
from sekiro_tracker.endings import ENDINGS, Ending
from sekiro_tracker.stats_reader import NG_PLUS_OFFSET, PLAY_TIME_OFFSET, STEAM_ID_OFFSET

ACCOUNT, OTHER = 76561197960265729, 76561197960265730
STEP_A, STEP_B = [req.id for req in ENDINGS[0].requirements][:2]


class App:
    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.root = root
        self.file = root / characters.FILE_NAME
        self.names = root / characters.OLD_NAMES
        self.endings = root / characters.OLD_ENDINGS
        self.save: Any = root / str(ACCOUNT) / "S0000.sl2"
        monkeypatch.setattr(tracker, "OUTPUT_PATH", root / "achievement_state.json")
        monkeypatch.setattr(server, "STATE_PATH", root / "achievement_state.json")
        monkeypatch.setattr(server.app_settings, "SETTINGS_PATH", root / "settings.json")
        monkeypatch.setattr(server.app_settings, "save_path", lambda: self.save)
        self.steam: dict[int, dict[str, bool | None] | None] = {
            ACCOUNT: {"Shura": True},
            OTHER: {"Shura": False},
        }
        monkeypatch.setattr(server, "read_achievements", lambda id: self.steam.get(id))
        self.client: FlaskClient = server.app.test_client()

    def write(self, *hours: int | None, account: int | str = ACCOUNT, ng: int = 0) -> None:
        self.save = self.root / str(account) / "S0000.sl2"
        data = bytearray(0xA00484 + 10)
        data[0] = 1
        for index, time in enumerate(hours):
            if time is None:
                continue
            slot = blank_slot()
            slot[NG_PLUS_OFFSET] = ng
            struct.pack_into("<I", slot, PLAY_TIME_OFFSET, time)
            struct.pack_into("<Q", slot, STEAM_ID_OFFSET, ACCOUNT + index)
            data[0xA00484 + index] = 1
            start = 0x310 + index * 0x100010
            data[start : start + SLOT_SIZE] = slot
        self.save.parent.mkdir(exist_ok=True)
        self.save.write_bytes(data)

    def play(self, *hours: int | None, account: int | str = ACCOUNT, ng: int = 0) -> dict:
        self.write(*hours, account=account, ng=ng)
        tracker.update_snapshot(self.save, None)
        return self.shown()

    def state(self) -> dict:
        before = {path: path.read_bytes() for path in self.root.glob("*.json")}
        response = self.client.get("/api/state")
        assert response.status_code == 200
        assert {path: path.read_bytes() for path in self.root.glob("*.json")} == before
        return response.get_json()

    def shown(self) -> dict:
        return self.state()["characters"]

    def post(self, url: str, slot: str = "0", id: str | None = None, **fields) -> int:
        body = {"slot": slot, "character": id or self.shown()[slot]["id"], **fields}
        return self.client.post(f"/api/{url}", json=body).status_code

    def fill(self, name: str = "Wolf", step: str = STEP_A) -> None:
        assert self.post("slot-names", name=f" {name} ") == 200
        assert self.tick(step) == 200

    def tick(self, step: str, checked: bool = True, slot: str = "0", id: str | None = None) -> int:
        body = {"slot": slot, "character": id or self.shown()[slot]["id"]}
        return self.client.post(
            "/api/endings", json=body | {"id": step, "checked": checked}
        ).status_code

    def record(self, slot: str = "0", account: int = ACCOUNT) -> dict:
        return json.loads(self.file.read_text())["accounts"][str(account)]["slots"][slot]


@pytest.fixture
def app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> App:
    return App(tmp_path, monkeypatch)


def content(character: dict) -> tuple[str, list[str]]:
    return character["name"], character["endings"]


WOLF = ("Wolf", [STEP_A])


def test_names_and_ticks_stay_with_their_character(app: App) -> None:
    app.play(100, 200)
    app.fill()
    shown = app.play(150, 250)
    assert content(shown["0"]) == WOLF
    assert content(shown["1"]) == ("", [])
    assert app.tick(STEP_A, False) == 200
    assert app.post("slot-names", name="") == 200
    assert content(app.shown()["0"]) == ("", [])


def test_new_game_plus_keeps_everything(app: App) -> None:
    app.play(100)
    app.fill()
    shown = app.play(101, ng=1)
    assert content(shown["0"]) == WOLF
    assert "ask" not in shown["0"]


@pytest.mark.parametrize("between", [None, "emptied"])
def test_a_reused_slot_asks_and_new_starts_blank(app: App, between: str | None) -> None:
    app.play(100)
    app.fill()
    if between:
        assert app.play() == {}
    character = app.play(300 if between else 5)["0"]
    assert content(character) == ("", [])
    assert character["ask"] == {"name": "Wolf", "ticks": 1}
    assert app.tick(STEP_B) == app.post("slot-names", name="Owl") == 409
    assert app.post("characters", answer="undo") == 409
    assert app.play(400)["0"]["ask"]

    assert app.post("characters", answer="new") == 200
    character = app.play(401)["0"]
    assert content(character) == ("", [])
    assert "ask" not in character
    assert character["previous"] == {"name": "Wolf", "ticks": 1}
    assert app.record()["previous"] == [{"name": "Wolf", "endings": {STEP_A: True}, "owed": []}]


def test_a_restored_backup_keeps_everything_after_same(app: App) -> None:
    app.play(100)
    app.fill()
    assert app.play(50)["0"]["ask"]
    assert app.post("characters", answer="same") == 200
    for hours in (50, 60):
        character = app.play(hours)["0"]
        assert content(character) == WOLF
        assert "ask" not in character


def test_a_wrong_new_can_be_undone_both_ways(app: App) -> None:
    app.play(100)
    app.fill()
    app.play(5)
    assert app.post("characters", answer="new") == 200
    app.fill("Owl", STEP_B)
    assert app.post("characters", answer="undo") == 200
    assert content(app.shown()["0"]) == WOLF
    assert app.shown()["0"]["previous"]["name"] == "Owl"
    assert app.post("characters", answer="undo") == 200
    assert content(app.shown()["0"]) == ("Owl", [STEP_B])


def test_two_replacements_keep_both_old_characters(app: App) -> None:
    app.play(100)
    app.fill()
    app.play(5)
    app.post("characters", answer="new")
    app.fill("Owl", STEP_B)
    app.play(1)
    app.post("characters", answer="new")
    assert [row["name"] for row in app.record()["previous"]] == ["Wolf", "Owl"]


def test_nothing_to_lose_means_no_question(app: App) -> None:
    app.play(100)
    app.tick(STEP_A)
    app.tick(STEP_A, False)
    assert "ask" not in app.play(5)["0"]


def test_a_longer_played_replacement_made_while_closed_is_not_noticed(app: App) -> None:
    app.play(100)
    app.fill()
    assert content(app.play(900)["0"]) == WOLF


def test_an_answer_or_edit_for_an_older_character_is_refused(app: App) -> None:
    old = app.play(100)["0"]["id"]
    app.fill()
    asked = app.play(50)["0"]["id"]
    again = app.play(20)["0"]["id"]
    assert len({old, asked, again}) == 3
    assert app.post("characters", id=asked, answer="new") == 409
    assert app.tick(STEP_B, id=old) == 409
    assert app.post("characters", id=again, answer="same") == 200
    assert app.post("characters", id=again, answer="new") == 409
    assert content(app.shown()["0"]) == WOLF


def test_accounts_stay_apart_and_come_back(app: App) -> None:
    app.play(100)
    app.fill()
    mine = app.shown()["0"]["id"]
    assert content(app.play(5, account=OTHER)["0"]) == ("", [])
    app.fill("Owl", STEP_B)
    assert app.tick(STEP_B, id=mine) == 409
    character = app.play(100)["0"]
    assert content(character) == WOLF
    assert "ask" not in character
    assert content(app.play(5, account=OTHER)["0"]) == ("Owl", [STEP_B])


def test_an_old_snapshot_waits_instead_of_mixing_accounts(app: App) -> None:
    app.play(100)
    app.fill()
    app.write(5, account=OTHER)
    state = app.state()
    assert state["waiting"] is True
    assert state["slots"] == state["characters"] == {}
    assert "account_materials" not in state
    shura = next(row for row in state["achievements"] if row["name"] == "Shura")
    assert shura["complete"] is False
    assert all(row["defeated"] is None for row in state["bosses"]["hidden"])
    tracker.update_snapshot(app.save, None)
    assert "waiting" not in app.state()


def test_an_unknown_account_says_so_and_saves_nothing(app: App) -> None:
    app.names.write_text('{"0": "Wolf"}')
    assert app.play(100, 200, account="backup") == {}
    state = app.state()
    assert "which Steam account" in state["characters_error"]
    assert list(state["slots"]) == ["0", "1"]
    assert app.tick(STEP_A, id="x") == app.post("slot-names", id="x", name="Owl") == 409
    assert not app.file.exists()
    assert app.play(100, 200)["0"]["name"] == "Wolf"


def test_a_backup_folder_named_with_digits_uses_the_owner_in_the_save(app: App) -> None:
    app.play(100)
    app.fill()
    assert content(app.play(100, account="20261230")["0"]) == WOLF


def test_old_names_and_ticks_move_to_the_first_save(app: App) -> None:
    app.names.write_text('{"0": "Wolf", "7": "Owl"}')
    app.endings.write_text(json.dumps({STEP_A: True, STEP_B: False}))
    old = app.names.read_text(), app.endings.read_text()
    assert app.play() == {}
    assert app.play(None, account=OTHER) == {}
    shown = app.play(100, 200)
    assert content(shown["0"]) == WOLF
    assert content(shown["1"]) == ("", [STEP_A])
    assert app.state()["copied_notice"] is True
    assert app.client.post("/api/characters/notice", json={}).status_code == 200
    assert app.state()["copied_notice"] is False

    app.tick(STEP_A, False)
    app.post("slot-names", name="")
    assert content(app.play(101, 201)["0"]) == ("", [])
    assert content(app.play(5, account=OTHER)["0"]) == ("", [])
    assert app.state()["copied_notice"] is False
    assert (app.names.read_text(), app.endings.read_text()) == old
    later = app.play(101, 201, *[None] * 5, 9)["7"]
    assert later["ask"] == {"name": "Owl", "ticks": 0}


BELL, FATHER = "purification_bell_charm", "purification_owl_father"


def before_the_split(app: App, ticks: dict[str, bool]) -> None:
    data = json.loads(app.file.read_text())
    data.pop("version")
    (account,) = data["accounts"].values()
    account["slots"]["0"]["endings"] = dict(ticks)
    account["slots"]["0"]["previous"] = [{"name": "Old", "endings": dict(ticks), "owed": []}]
    app.file.write_text(json.dumps(data))


@pytest.mark.parametrize("source", ["old file", "old record"])
@pytest.mark.parametrize("unticked", [BELL, FATHER])
def test_the_combined_step_gives_credit_for_both_once(app: App, source: str, unticked: str) -> None:
    if source == "old file":
        app.endings.write_text(json.dumps({FATHER: True}))
        app.play(100)
    else:
        app.play(100)
        before_the_split(app, {FATHER: True})
    assert set(app.shown()["0"]["endings"]) == {BELL, FATHER}
    assert set(app.play(101)["0"]["endings"]) == {BELL, FATHER}
    left = [step for step in (BELL, FATHER) if step != unticked]
    assert app.tick(unticked, False) == 200
    assert app.shown()["0"]["endings"] == left
    assert app.play(102)["0"]["endings"] == left
    assert app.tick(left[0], False) == 200
    assert app.play(103)["0"]["endings"] == []


@pytest.mark.parametrize("ticks", [{}, {FATHER: False}])
def test_no_credit_without_the_combined_tick(app: App, ticks: dict[str, bool]) -> None:
    app.play(100)
    before_the_split(app, ticks)
    assert app.shown()["0"]["endings"] == []
    assert app.tick(FATHER) == 200
    assert app.play(101)["0"]["endings"] == [FATHER]


def saved(app: App) -> dict:
    return json.loads(app.file.read_text())


@pytest.mark.parametrize("restarted", [True, False])
def test_an_older_record_is_saved_once_without_new_play_time(app: App, restarted: bool) -> None:
    app.play(100)
    before_the_split(app, {FATHER: True})
    seen = None if restarted else tracker._file_version(app.save)
    tracker.update_snapshot(app.save, seen)
    assert saved(app)["version"] == characters.VERSION
    row = app.record()
    assert row["endings"] == row["previous"][0]["endings"] == {BELL: True, FATHER: True}
    written = app.file.stat().st_mtime_ns
    tracker.update_snapshot(app.save, None)
    assert app.file.stat().st_mtime_ns == written
    assert app.tick(BELL, False) == 200
    tracker.update_snapshot(app.save, None)
    assert app.shown()["0"]["endings"] == [FATHER]


@pytest.mark.parametrize("restarted", [True, False])
def test_a_failed_conversion_keeps_the_record_and_tries_again(
    app: App, monkeypatch: pytest.MonkeyPatch, restarted: bool
) -> None:
    app.play(100)
    before_the_split(app, {FATHER: True, STEP_A: True})
    old = app.file.read_bytes()
    seen = None if restarted else tracker._file_version(app.save)
    replace = os.replace

    def fail_for_the_record(source: Path, target: Path) -> None:
        if target == app.file:
            raise PermissionError("in use")
        replace(source, target)

    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", fail_for_the_record)
        for _ in range(2):
            with pytest.raises((StateFileError, PermissionError)):
                tracker.update_snapshot(app.save, seen)
            assert app.file.read_bytes() == old
            assert not list(app.root.glob("*.tmp"))
    tracker.update_snapshot(app.save, seen)
    assert saved(app)["version"] == characters.VERSION
    assert set(app.shown()["0"]["endings"]) == {BELL, FATHER, STEP_A}
    assert app.tick(BELL, False) == 200
    tracker.update_snapshot(app.save, None)
    assert set(app.shown()["0"]["endings"]) == {FATHER, STEP_A}


@pytest.mark.parametrize("changed_format", [True, False])
def test_a_record_from_a_newer_version_is_never_changed(app: App, changed_format: bool) -> None:
    id = app.play(100)["0"]["id"]
    app.fill()
    data = saved(app) | {"version": characters.VERSION + 1}
    if changed_format:
        data = {"version": characters.VERSION + 1, "people": []}
    app.file.write_text(json.dumps(data))
    newer = app.file.read_bytes()

    def refuses_everything() -> None:
        state = app.state()
        assert state["characters"] == {}
        assert "newer version" in state["characters_error"]
        assert state["slots"]["0"]["stats"]["play_time"] == 100
        assert app.tick(STEP_B, id=id) == app.post("slot-names", id=id, name="Owl") == 500
        assert app.post("characters", id=id, answer="undo") == 500
        assert app.client.post("/api/characters/notice", json={}).status_code == 500
        assert app.file.read_bytes() == newer

    refuses_everything()
    for seen in (tracker._file_version(app.save), None):
        with pytest.raises(StateFileError, match="newer version"):
            tracker.update_snapshot(app.save, seen)
        refuses_everything()


def replaced_after_the_first_read(
    app: App, monkeypatch: pytest.MonkeyPatch, replacement: str
) -> None:
    load_json = characters.load_json
    reads = []

    def read(path: Path, default: Any) -> Any:
        data = load_json(path, default)
        if path == app.file and not reads:
            reads.append(path)
            app.file.write_text(replacement)
        return data

    monkeypatch.setattr(characters, "load_json", read)


def replacements(app: App) -> dict[str, str]:
    same_version = saved(app)
    (account,) = same_version["accounts"].values()
    account["slots"]["0"]["name"] = "Someone else"
    newer = {"version": characters.VERSION + 1, "people": []}
    return {
        "newer": json.dumps(newer),
        "same version": json.dumps(same_version),
        "damaged": "{",
    }


@pytest.mark.parametrize("kind", ["newer", "same version", "damaged"])
@pytest.mark.parametrize("old_record", [True, False])
@pytest.mark.parametrize("read_before", [True, False])
def test_a_check_never_writes_over_a_file_someone_else_changed(
    app: App, monkeypatch: pytest.MonkeyPatch, kind: str, old_record: bool, read_before: bool
) -> None:
    app.play(100)
    app.fill()
    replacement = replacements(app)[kind]
    if old_record:
        before_the_split(app, {FATHER: True})
    seen = tracker._file_version(app.save) if read_before else None
    with monkeypatch.context() as patch:
        replaced_after_the_first_read(app, patch, replacement)
        if old_record:
            with pytest.raises(StateFileError):
                tracker.update_snapshot(app.save, seen)
        else:
            tracker.update_snapshot(app.save, seen)
    assert app.file.read_text() == replacement
    if kind == "same version":
        tracker.update_snapshot(app.save, seen)
        assert app.shown()["0"]["name"] == "Someone else"
        assert app.state()["characters_error"] == ""
    else:
        with pytest.raises(StateFileError):
            tracker.update_snapshot(app.save, seen)
    assert app.file.read_text() == replacement


@pytest.mark.parametrize("kind", ["newer", "same version", "damaged"])
@pytest.mark.parametrize("edit", ["tick", "name", "undo"])
def test_an_edit_is_refused_when_someone_else_changed_the_file(
    app: App, monkeypatch: pytest.MonkeyPatch, kind: str, edit: str
) -> None:
    app.play(100)
    app.fill()
    app.play(5)
    assert app.post("characters", answer="new") == 200
    id = app.shown()["0"]["id"]
    body = {"slot": "0", "character": id}
    url, body = {
        "tick": ("endings", body | {"id": STEP_B, "checked": True}),
        "name": ("slot-names", body | {"name": "Owl"}),
        "undo": ("characters", body | {"answer": "undo"}),
    }[edit]
    replacement = replacements(app)[kind]
    with monkeypatch.context() as patch:
        replaced_after_the_first_read(app, patch, replacement)
        response = app.client.post(f"/api/{url}", json=body)
    assert response.status_code == 500
    if kind != "damaged":
        assert "nothing was saved" in response.get_json()["error"]
    assert app.file.read_text() == replacement
    if kind == "same version":
        assert app.client.post(f"/api/{url}", json=body).status_code == 200
        assert app.file.read_text() != replacement


def test_an_empty_version_is_damage_not_an_old_record(app: App) -> None:
    app.play(100)
    before_the_split(app, {FATHER: True})
    damaged = json.dumps(saved(app) | {"version": None})
    app.file.write_text(damaged)
    for seen in (tracker._file_version(app.save), None):
        with pytest.raises(StateFileError, match="damaged"):
            tracker.update_snapshot(app.save, seen)
    assert "damaged" in app.state()["characters_error"]
    assert app.tick(BELL, id="x") == 500
    assert app.file.read_text() == damaged


def test_a_set_aside_character_gets_the_credit_too(app: App) -> None:
    app.play(100)
    before_the_split(app, {FATHER: True})
    assert app.post("characters", answer="undo") == 200
    shown = app.shown()["0"]
    assert (shown["name"], set(shown["endings"])) == ("Old", {BELL, FATHER})


@pytest.mark.parametrize("old", [True, False])
def test_a_late_copy_splits_only_what_the_old_file_says(app: App, old: bool) -> None:
    app.endings.write_text("{")
    app.play(100, 200)
    assert app.tick(FATHER) == 200
    assert app.tick(BELL, slot="1") == app.tick(BELL, False, slot="1") == 200
    app.endings.write_text(json.dumps({FATHER: old, STEP_A: True}))
    shown = app.play(101, 201)
    assert set(shown["0"]["endings"]) == {STEP_A, FATHER} | ({BELL} if old else set())
    assert set(shown["1"]["endings"]) == {STEP_A} | ({FATHER} if old else set())


def test_a_new_player_gets_no_notice(app: App) -> None:
    app.play(100)
    assert app.state()["copied_notice"] is False
    assert json.loads(app.file.read_text())["claimed"] is True


@pytest.mark.parametrize("damage", ["{", "[]", '{"0": 1}'])
@pytest.mark.parametrize("which", ["names", "endings"])
def test_a_damaged_old_file_is_reported_and_copied_once_repaired(
    app: App, which: str, damage: str
) -> None:
    good = {"names": '{"0": "Wolf"}', "endings": json.dumps({STEP_A: True})}
    for name, text in good.items():
        getattr(app, name).write_text(text)
    broken = getattr(app, which)
    broken.write_text(damage)
    character = app.play(100)["0"]
    assert content(character) == (("", [STEP_A]) if which == "names" else ("Wolf", []))
    assert broken.name in app.state()["characters_error"]
    assert broken.read_text() == damage
    assert app.tick(STEP_B) == 200

    broken.write_text(good[which])
    character = app.play(101)["0"]
    assert (character["name"], set(character["endings"])) == ("Wolf", {STEP_A, STEP_B})
    assert app.state()["characters_error"] == ""


GOOD = {"names": '{"0": "Wolf"}', "endings": json.dumps({STEP_A: True})}


@pytest.mark.parametrize("broken", [["names"], ["endings"], ["names", "endings"]])
def test_repaired_old_files_go_to_the_first_account_only(app: App, broken: list[str]) -> None:
    for name, text in GOOD.items():
        getattr(app, name).write_text("{" if name in broken else text)
    app.play(100)
    for name in broken:
        getattr(app, name).write_text(GOOD[name])
    assert content(app.play(5, 6, account=OTHER)["0"]) == ("", [])
    assert app.state()["characters_error"] == ""
    shown = app.play(100, 200)
    assert content(shown["0"]) == WOLF
    assert content(shown["1"]) == ("", [])


def test_a_read_without_characters_does_not_claim_the_old_files(app: App) -> None:
    for name in GOOD:
        getattr(app, name).write_text("{")
    assert app.play(account=OTHER) == {}
    app.play(100)
    for name, text in GOOD.items():
        getattr(app, name).write_text(text)
    assert content(app.play(5, account=OTHER)["0"]) == ("", [])
    assert content(app.play(100)["0"]) == WOLF


@pytest.mark.parametrize("answer", ["same", "new"])
def test_repaired_names_follow_the_character_not_the_slot(app: App, answer: str) -> None:
    app.names.write_text("{")
    app.endings.write_text(GOOD["endings"])
    app.play(100)
    assert app.play(5)["0"]["ask"] == {"name": "", "ticks": 1}
    assert app.post("characters", answer=answer) == 200
    app.names.write_text(GOOD["names"])
    character = app.play(6)["0"]
    if answer == "new":
        assert content(character) == ("", [])
        assert app.post("characters", answer="undo") == 200
    assert content(app.shown()["0"]) == WOLF


def test_a_character_with_only_unread_old_data_is_set_aside_without_a_question(app: App) -> None:
    for name in GOOD:
        getattr(app, name).write_text("{")
    app.play(100)
    for hours in (50, 20, 5):
        character = app.play(hours)["0"]
        assert content(character) == ("", [])
        assert "ask" not in character
        assert "previous" not in character
    assert app.post("characters", answer="undo") == 409
    app.fill("Owl", STEP_B)
    for name, text in GOOD.items():
        getattr(app, name).write_text(text)
    character = app.play(6)["0"]
    assert content(character) == ("Owl", [STEP_B])
    assert character["previous"] == {"name": "Wolf", "ticks": 1}
    assert app.post("characters", answer="undo") == 200
    assert content(app.shown()["0"]) == WOLF


@pytest.mark.parametrize("which", ["names", "endings"])
def test_a_missing_file_keeps_its_claim_until_it_is_read(app: App, which: str) -> None:
    file = getattr(app, which)
    file.write_text("{")
    app.write(100)
    version = tracker.update_snapshot(app.save, None)
    assert file.name in app.state()["characters_error"]
    file.unlink()
    for _ in range(2):
        before = app.file.stat().st_mtime_ns
        assert tracker.update_snapshot(app.save, version) == version
        assert app.file.stat().st_mtime_ns == before
        assert app.state()["characters_error"] == ""
    file.write_text(GOOD[which])
    tracker.update_snapshot(app.save, version)
    character = app.shown()["0"]
    assert content(character) == (("Wolf", []) if which == "names" else ("", [STEP_A]))


def test_a_file_missing_at_the_first_read_is_never_claimed(app: App) -> None:
    app.play(100)
    for name, text in GOOD.items():
        getattr(app, name).write_text(text)
    assert content(app.play(101)["0"]) == ("", [])


def test_a_late_copy_keeps_what_the_player_did(app: App) -> None:
    app.names.write_text("{")
    app.endings.write_text("{")
    app.play(100, 200, 300)
    assert app.post("slot-names", name="Owl") == 200
    assert app.post("slot-names", slot="1", name="") == 200
    assert app.tick(STEP_A) == app.tick(STEP_A, False) == 200
    app.names.write_text('{"0": "Wolf", "1": "Wolf", "2": "Wolf"}')
    app.endings.write_text(json.dumps({STEP_A: True, STEP_B: True}))
    shown = app.play(101, 201, 301)
    assert content(shown["0"]) == ("Owl", [STEP_B])
    assert [shown[slot]["name"] for slot in "12"] == ["", "Wolf"]


def test_a_repaired_file_is_copied_without_a_new_game_save(app: App) -> None:
    for name in GOOD:
        getattr(app, name).write_text("{")
    app.write(100)
    version = tracker.update_snapshot(app.save, None)
    snapshot = server.STATE_PATH.read_bytes()
    assert tracker.update_snapshot(app.save, version) == version
    for name, text in GOOD.items():
        getattr(app, name).write_text(text)
    assert tracker.update_snapshot(app.save, version) == version
    assert content(app.shown()["0"]) == WOLF
    assert server.STATE_PATH.read_bytes() == snapshot


@pytest.mark.parametrize("current", ["other account", "no save"])
def test_nothing_is_shown_or_changed_unless_its_save_is_current(app: App, current: str) -> None:
    app.endings.write_text(json.dumps({STEP_A: True}))
    old = app.play(100)["0"]["id"]
    app.fill()
    before = app.file.read_bytes()
    if current == "no save":
        app.save = None
    else:
        app.write(5, account=OTHER)
    state = app.state()
    assert state["slots"] == state["characters"] == {}
    assert state["copied_notice"] is False
    assert state["waiting"] is (current == "other account")
    assert app.post("slot-names", id=old, name="Owl") == 409
    assert app.tick(STEP_B, id=old) == 409
    assert app.post("characters", id=old, answer="undo") == 409
    assert app.client.post("/api/characters/notice", json={}).status_code == 409
    assert app.file.read_bytes() == before


def test_a_crash_while_copying_changes_nothing(app: App, monkeypatch: pytest.MonkeyPatch) -> None:
    app.names.write_text('{"0": "Wolf"}')
    app.endings.write_text(json.dumps({STEP_A: True}))
    with monkeypatch.context() as patch:
        patch.setattr("sekiro_tracker.characters.save_json", _fail)
        with pytest.raises(StateFileError):
            app.play(100)
        assert not app.file.exists()
        assert app.shown() == {}
        assert "can't be saved" in app.state()["characters_error"]
    assert content(app.play(100)["0"]) == WOLF


def _fail(*_args) -> None:
    raise PermissionError("in use")


@pytest.mark.parametrize(
    "damage",
    [
        "{",
        "[]",
        '{"claimed": true, "accounts": {"1": {}}}',
        '{"version": "3", "claimed": true, "accounts": {}}',
    ],
)
def test_a_damaged_record_is_left_alone_and_the_rest_still_shows(app: App, damage: str) -> None:
    app.play(100)
    app.fill()
    app.file.write_text(damage)
    with pytest.raises(StateFileError):
        app.play(200)
    state = app.state()
    assert state["slots"]["0"]["stats"]["play_time"] == 200
    assert state["characters"] == {}
    assert app.file.name in state["characters_error"]
    assert app.tick(STEP_B, id="x") == 500
    assert app.file.read_text() == damage


def test_a_reused_slot_never_shows_the_old_name_when_saving_fails(
    app: App, monkeypatch: pytest.MonkeyPatch
) -> None:
    app.play(100)
    app.fill()
    with monkeypatch.context() as patch:
        patch.setattr("sekiro_tracker.characters.save_json", _fail)
        with pytest.raises(StateFileError):
            app.play(5)
    assert app.shown() == {}
    assert app.play(5)["0"]["ask"]


def test_the_page_never_gets_account_ids_or_paths_from_the_record(app: App) -> None:
    app.play(100)
    app.fill()
    app.play(5)
    state = app.state()
    for slot in state["slots"].values():
        slot["stats"].pop("steam_id")
    text = json.dumps(state)
    assert str(ACCOUNT) not in text
    assert str(app.root) not in text
    for url in (f"/{app.file.name}", f"/..%2f{app.file.name}"):
        assert app.client.get(url).status_code == 404


@pytest.mark.parametrize("ending", ENDINGS, ids=lambda ending: ending.id)
def test_an_ending_steam_has_is_locked_for_every_character(app: App, ending: Ending) -> None:
    assert ending.achievement in ACHIEVEMENTS
    app.steam[ACCOUNT] = {}
    step = ending.requirements[0].id
    app.play(100, 200)
    assert app.tick(step) == 200
    saved = app.file.read_bytes()

    app.steam[ACCOUNT] = {ending.achievement: True}
    state = app.state()
    assert state["endings_completed"] == [ending.id]
    assert [row["endings"] for row in state["characters"].values()] == [[step], []]
    for slot in "01":
        for requirement in ending.requirements:
            for checked in (True, False):
                assert app.tick(requirement.id, checked, slot) == 409
    assert app.file.read_bytes() == saved
    other = next(row for row in ENDINGS if row is not ending)
    assert app.tick(other.requirements[0].id) == 200

    app.steam[ACCOUNT] = {ending.achievement: False}
    assert app.state()["endings_completed"] == []
    assert app.tick(step, False) == 200


@pytest.mark.parametrize("value", [False, None, "missing", "unreadable"])
def test_an_ending_steam_cannot_confirm_stays_manual(app: App, value: bool | str | None) -> None:
    unread = {"missing": {}, "unreadable": None}
    app.steam[ACCOUNT] = (
        unread[value]
        if isinstance(value, str)
        else {ending.achievement: value for ending in ENDINGS}
    )
    app.play(100)
    assert app.state()["endings_completed"] == []
    for ending in ENDINGS:
        assert app.tick(ending.requirements[0].id) == 200
        assert app.tick(ending.requirements[0].id, False) == 200


def test_a_locked_step_says_why_and_a_wrong_character_comes_first(app: App) -> None:
    app.play(100)
    step = next(row for row in ENDINGS if row.id == "shura").requirements[0].id
    body = {"slot": "0", "character": app.shown()["0"]["id"], "id": step, "checked": False}
    answer = app.client.post("/api/endings", json=body)
    assert answer.status_code == 409
    assert answer.get_json() == {
        "error": "Steam shows this ending as completed, so its steps are locked",
        "completed": "shura",
    }
    answer = app.client.post("/api/endings", json=body | {"character": "x"})
    assert answer.status_code == 409
    assert "completed" not in answer.get_json()


def test_a_locked_ending_shows_while_asking_and_without_characters(app: App) -> None:
    app.play(100)
    app.fill()
    assert app.play(5)["0"]["ask"]
    assert app.state()["endings_completed"] == ["shura"]
    assert app.tick("shura_trigger", False) == 409
    assert app.play() == {}
    assert app.state()["endings_completed"] == ["shura"]
    (app.root / "achievement_state.json").unlink()
    answer = app.client.get("/api/state")
    assert answer.status_code == 200
    assert answer.get_json()["slots"] == {}
    assert answer.get_json()["endings_completed"] == ["shura"]


def test_a_locked_ending_does_not_reach_another_account(app: App) -> None:
    app.play(100)
    assert app.state()["endings_completed"] == ["shura"]
    app.write(5, account=OTHER)
    assert app.state()["endings_completed"] == []
    app.play(5, account=OTHER)
    assert app.state()["endings_completed"] == []
    assert app.tick("shura_trigger") == 200
    app.play(101)
    assert app.state()["endings_completed"] == ["shura"]
    assert app.record()["endings"] == {}


def steam_rows(state: dict) -> tuple[bool | None, bool | None, bool]:
    shura = next(row for row in state["achievements"] if row["name"] == "Shura")
    return (
        shura["complete"],
        state["bosses"]["man_without_equal"],
        state["bosses"]["steam_available"],
    )


@pytest.mark.parametrize("folder", ["backup", "20270101"])
def test_a_backup_folder_uses_the_account_stored_in_the_save(app: App, folder: str) -> None:
    app.steam[ACCOUNT] = {"Shura": True, "Man Without Equal": True}
    app.play(100, account=folder)
    assert app.tick(STEP_A) == 200
    saved = app.file.read_bytes()
    state = app.state()
    assert state["endings_completed"] == ["shura"]
    assert steam_rows(state) == (True, True, True)
    assert app.tick("shura_trigger", False) == app.tick("shura_trigger") == 409
    assert app.file.read_bytes() == saved


@pytest.mark.parametrize("folder", ["backup", "20270101"])
def test_a_stale_snapshot_never_lends_its_account(app: App, folder: str) -> None:
    app.steam[ACCOUNT] = {"Shura": True, "Man Without Equal": True}
    character = app.play(100, account=folder)["0"]["id"]
    for other, expected in ((OTHER, (False, None, True)), ("other backup", (None, None, False))):
        app.write(100, account=other)
        state = app.state()
        assert state["waiting"] is True
        assert state["endings_completed"] == []
        assert steam_rows(state) == expected
        assert app.tick("shura_trigger", id=character) == 409
    assert app.record()["endings"] == {}


@pytest.mark.parametrize("folder", ["backup", "20270101"])
def test_an_unknown_owner_locks_nothing(app: App, folder: str) -> None:
    app.play(100, 200, account=folder)
    state = app.state()
    assert "which Steam account" in state["characters_error"]
    assert state["endings_completed"] == []
    assert steam_rows(state) == (None, None, False)
    assert app.tick("shura_trigger", id="x") == 409
    assert not app.file.exists()

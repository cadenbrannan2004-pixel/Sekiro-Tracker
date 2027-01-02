import json
import os
import time
import struct
from collections.abc import Callable
from pathlib import Path

import pytest

from sekiro_tracker import app_settings, save_reader, server, tracker

OWNER = "76561197960265729"
OTHER = "76561197960265730"


class Stop(Exception):
    pass


class Game:
    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch, good: bytes) -> None:
        self.root, self.monkeypatch, self.good = root, monkeypatch, good
        self.save = root / "Sekiro" / OWNER / "S0000.sl2"
        self.save.parent.mkdir(parents=True)
        self.client = server.app.test_client()
        self.time = 1_700_000_000

    def write(self, data: bytes | None = None) -> None:
        self.save.write_bytes(self.good if data is None else data)
        self.time += 10
        os.utime(self.save, (self.time, self.time))

    def cut_short(self) -> None:
        self.write(self.good[:0x300000])

    def lock(self) -> None:
        self.write()
        self.monkeypatch.setattr(tracker, "read_save_file", self._locked)

    def _locked(self, path: Path) -> bytes:
        raise PermissionError(f"{path} is in use")

    def unlock(self) -> None:
        self.monkeypatch.setattr(tracker, "read_save_file", save_reader.read_save_file)

    def state(self) -> dict:
        response = self.client.get("/api/state")
        assert response.status_code == 200
        text = response.get_data(as_text=True)
        assert OWNER not in text
        assert str(self.root) not in text
        return response.get_json()

    def problem(self) -> str:
        return self.state()["save_problem"]

    def run(self, *steps: Callable[[], object]) -> None:
        left = iter(steps)

        def sleep(_seconds: float) -> None:
            step = next(left, None)
            if step is None:
                raise Stop
            step()

        self.monkeypatch.setattr(tracker.read_again, "wait", sleep)
        with pytest.raises(Stop):
            tracker.run()


@pytest.fixture
def game(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, synthetic_save: bytes) -> Game:
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(save_reader, "active_steam_id64", lambda: None)
    monkeypatch.setattr(server, "read_achievements", lambda _steam_id: None)
    monkeypatch.setattr(app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(tracker, "OUTPUT_PATH", tmp_path / "achievement_state.json")
    monkeypatch.setattr(server, "STATE_PATH", tracker.OUTPUT_PATH)
    monkeypatch.setattr(tracker, "save_problem", None)
    monkeypatch.setattr(tracker, "last_read", None)
    return Game(tmp_path, monkeypatch, synthetic_save)


def same_progress(game: Game, problem: str) -> Callable[[], None]:
    def check() -> None:
        state = game.state()
        assert (list(state["slots"]), state["save_problem"]) == (["1"], problem)
        assert "waiting" not in state

    return check


@pytest.mark.parametrize("custom", [False, True])
@pytest.mark.parametrize(
    ("harm", "problem"),
    [("cut_short", "unreadable"), ("lock", "unreadable"), ("delete", "missing")],
)
def test_a_lasting_problem_warns_keeps_progress_and_clears(
    game: Game, harm: str, problem: str, custom: bool
) -> None:
    game.write()
    if custom:
        assert app_settings.update({"savePath": str(game.save)}) is None
    break_save = {"cut_short": game.cut_short, "lock": game.lock, "delete": game.save.unlink}[harm]

    def recover() -> None:
        same_progress(game, problem)()
        game.unlock()
        game.write()

    game.run(
        break_save,
        same_progress(game, ""),
        same_progress(game, ""),
        recover,
        same_progress(game, ""),
    )


def test_a_failed_read_between_good_ones_never_warns(game: Game) -> None:
    game.write()
    steps: list[Callable[[], object]] = []
    for _ in range(tracker.FAILED_READS_BEFORE_WARNING + 1):
        steps += [game.cut_short, same_progress(game, ""), game.write, same_progress(game, "")]
    game.run(*steps)


def test_no_save_and_still_reading_are_different(game: Game) -> None:
    state = game.state()
    assert (state["save_problem"], state["waiting"], state["slots"]) == ("missing", False, {})
    game.write()
    state = game.state()
    assert (state["save_problem"], state["waiting"], state["slots"]) == ("", True, {})
    game.run()
    same_progress(game, "")()


def test_a_save_that_was_never_readable_says_so(game: Game) -> None:
    game.cut_short()
    game.run(lambda: None, lambda: None)
    state = game.state()
    assert (state["save_problem"], state["waiting"], state["slots"]) == ("unreadable", True, {})


def test_choosing_another_save_drops_the_old_warning(game: Game) -> None:
    game.cut_short()
    game.run(lambda: None, lambda: None)
    assert game.problem() == "unreadable"
    other = game.root / "other" / "S0000.sl2"
    other.parent.mkdir()
    other.write_bytes(game.good)
    assert app_settings.update({"savePath": str(other)}) is None
    assert game.problem() == ""


def test_progress_from_a_save_chosen_by_hand_is_not_shown_after_it_is_cleared(game: Game) -> None:
    other = game.root / "other" / "S0000.sl2"
    other.parent.mkdir()
    other.write_bytes(game.good)
    assert app_settings.update({"savePath": str(other)}) is None
    game.run()
    same_progress(game, "")()
    assert app_settings.update({"savePath": ""}) is None
    state = game.state()
    assert (state["save_problem"], state["slots"]) == ("missing", {})


def test_a_problem_with_the_trackers_own_files_is_not_blamed_on_the_save(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*_args: object) -> None:
        raise tracker.StateFileError("characters.json is damaged or can't be read")

    monkeypatch.setattr(tracker.characters, "update", fail)
    game.write()
    game.run(lambda: None, lambda: None, lambda: None)
    same_progress(game, "")()


def restart(game: Game) -> None:
    game.monkeypatch.setattr(tracker, "last_read", None)
    game.monkeypatch.setattr(tracker, "save_problem", None)


def no_save_shown(game: Game) -> bool:
    state = game.state()
    return (state["save_problem"], state["slots"], state["characters"]) == ("missing", {}, {})


def test_old_progress_is_not_shown_after_a_restart_without_a_save(game: Game) -> None:
    game.write()
    game.run()
    game.save.unlink()
    same_progress(game, "")()
    restart(game)
    assert no_save_shown(game)


@pytest.mark.parametrize(("active", "kept"), [(None, True), (OWNER, True), (OTHER, False)])
def test_old_progress_is_only_kept_for_its_own_steam_account(
    game: Game, active: str | None, kept: bool
) -> None:
    game.write()
    game.run()
    game.save.unlink()
    game.monkeypatch.setattr(save_reader, "active_steam_id64", lambda: active and int(active))
    if kept:
        same_progress(game, "")()
    else:
        assert no_save_shown(game)


@pytest.mark.parametrize("custom", [False, True])
def test_nothing_can_be_changed_without_a_save(game: Game, custom: bool) -> None:
    game.write()
    if custom:
        assert app_settings.update({"savePath": str(game.save)}) is None
    game.run()
    state = game.state()
    assert state["can_edit"] is True
    who = {"slot": "1", "character": state["characters"]["1"]["id"]}
    step = server.ENDINGS[0].requirements[0].id
    edits = {
        "/api/slot-names": who | {"name": "Wolf"},
        "/api/characters": who | {"answer": "undo"},
        "/api/characters/notice": {},
        "/api/endings": who | {"id": step, "checked": True},
    }
    record = (game.root / "characters.json").read_bytes()
    game.save.unlink()
    assert game.state()["can_edit"] is False
    for url, body in edits.items():
        answer = game.client.post(url, json=body)
        assert (answer.status_code, "wasn't found" in answer.get_json()["error"]) == (409, True)
    assert (game.root / "characters.json").read_bytes() == record
    game.write()
    assert game.client.post("/api/slot-names", json=edits["/api/slot-names"]).status_code == 200


def test_a_chosen_save_that_is_gone_at_the_start_says_so_at_once(game: Game) -> None:
    game.write()
    assert app_settings.update({"savePath": str(game.save)}) is None
    game.run()
    game.save.unlink()
    same_progress(game, "")()
    restart(game)
    assert no_save_shown(game)


def test_the_steam_id_inside_a_save_never_reaches_the_page(game: Game) -> None:
    data = bytearray(game.good)
    struct.pack_into(
        "<Q", data, save_reader.FIRST_SLOT_OFFSET + save_reader.SLOT_STRIDE + 0x33E54, int(OWNER)
    )
    game.write(bytes(data))
    game.run()
    assert OWNER in tracker.OUTPUT_PATH.read_text()
    assert "steam_id" not in game.state()["slots"]["1"]["stats"]


@pytest.mark.parametrize("damage", ["{", "[]", "slots", "slot", "stats", "account"])
def test_damaged_progress_says_to_restart_and_a_restart_repairs_it(game: Game, damage: str) -> None:
    game.write()
    game.run()
    good = json.loads(tracker.OUTPUT_PATH.read_text())
    wrong = {
        "slots": good | {"slots": [1]},
        "slot": good | {"slots": {"1": 5}},
        "stats": good | {"slots": {"1": {"stats": []}}},
        "account": good | {"account": "me"},
    }
    tracker.OUTPUT_PATH.write_text(json.dumps(wrong[damage]) if damage in wrong else damage)
    answer = game.client.get("/api/state")
    assert answer.status_code == 500
    message = "The tracker can't read its saved progress. Restart the tracker"
    assert answer.get_json() == {"error": message}
    restart(game)
    state = game.state()
    assert (state["save_problem"], state["waiting"]) == ("", True)
    game.run()
    same_progress(game, "")()


def test_damaged_progress_does_not_hide_a_problem_with_the_save(game: Game) -> None:
    tracker.OUTPUT_PATH.write_text("{")
    assert no_save_shown(game)
    game.cut_short()
    game.run(lambda: None, lambda: None)
    assert game.problem() == "unreadable"


def test_going_back_to_a_save_does_not_bring_back_its_old_warning(game: Game) -> None:
    game.cut_short()
    other = game.root / "other" / "S0000.sl2"
    other.parent.mkdir()
    other.write_bytes(game.good)

    def choose(path: str) -> None:
        assert app_settings.update({"savePath": path}) is None

    def warned() -> None:
        assert game.problem() == "unreadable"
        choose(str(other))
        other.write_bytes(game.good[:0x300000])

    def back() -> None:
        choose("")
        assert game.problem() == ""

    game.run(lambda: None, lambda: None, warned, back, lambda: None)
    assert game.problem() == ""


def test_a_locked_names_file_is_not_blamed_on_the_save(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    game.write()

    def locked(_folder: Path) -> None:
        raise PermissionError("in use")

    monkeypatch.setattr(tracker.characters, "retry_old_files", locked)
    game.run(lambda: None, lambda: None, lambda: None, lambda: None)
    same_progress(game, "")()


def test_a_warning_that_clears_while_it_is_read_is_safe(monkeypatch: pytest.MonkeyPatch) -> None:
    class Clearing(tuple):
        def __getitem__(self, index):
            tracker.save_problem = None
            return super().__getitem__(index)

    monkeypatch.setattr(tracker, "save_problem", Clearing((None, "missing")))
    assert tracker.problem_with(None) == "missing"


def test_a_restore_makes_the_tracker_read_an_unchanged_save_again(game: Game) -> None:
    game.write()

    def ask() -> None:
        tracker.OUTPUT_PATH.unlink()
        tracker.read_again.set()

    def check() -> None:
        assert tracker.OUTPUT_PATH.exists()
        assert not tracker.read_again.is_set()

    game.run(ask, check)


def test_a_restore_is_noticed_without_waiting_for_the_next_check(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[object] = []

    def update(_save: Path, last_version: object) -> str:
        seen.append(last_version)
        if len(seen) == 2:
            raise KeyboardInterrupt
        tracker.read_again.set()
        return "read"

    game.write()
    monkeypatch.setattr(app_settings, "refresh_seconds", lambda: 30)
    monkeypatch.setattr(tracker, "update_snapshot", update)
    started = time.monotonic()
    with pytest.raises(KeyboardInterrupt):
        tracker.run()
    assert seen == [None, None] and time.monotonic() - started < 10


def test_a_restore_without_a_save_does_not_skip_the_wait(
    game: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(app_settings, "save_path", lambda: None)
    tracker.read_again.set()
    game.run(lambda: None)
    assert not tracker.read_again.is_set()

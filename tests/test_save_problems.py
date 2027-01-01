import os
from collections.abc import Callable
from pathlib import Path

import pytest

from sekiro_tracker import app_settings, save_reader, server, tracker

OWNER = "76561197960265729"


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

        self.monkeypatch.setattr(tracker.time, "sleep", sleep)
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

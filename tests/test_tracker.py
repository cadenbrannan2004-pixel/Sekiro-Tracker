import json
import os
from collections.abc import Callable
from pathlib import Path
from unittest.mock import Mock

import pytest

from sekiro_tracker import account_materials, save_reader, tracker

TIMESTAMP = 1_700_000_000_000_000_000
PREVIOUS = '{"updated": 1, "slots": {"0": {}}}'


class StopWatcher(Exception):
    pass


@pytest.fixture
def save(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "S0000.sl2"
    monkeypatch.setattr(tracker, "OUTPUT_PATH", tmp_path / "achievement_state.json")
    monkeypatch.setattr(tracker.app_settings, "save_path", lambda: path)
    monkeypatch.setattr(tracker.app_settings, "refresh_seconds", lambda: 1)
    tracker.OUTPUT_PATH.write_text(PREVIOUS)
    return path


def write_save(path: Path, data: bytes) -> None:
    path.write_bytes(data)
    os.utime(path, ns=(TIMESTAMP, TIMESTAMP))


def watch(monkeypatch: pytest.MonkeyPatch, *between_polls: Callable[[], object]) -> None:
    steps = iter(between_polls)

    def sleep(_seconds: float) -> None:
        step = next(steps, None)
        if step is None:
            raise StopWatcher
        step()

    monkeypatch.setattr(tracker.read_again, "wait", sleep)
    with pytest.raises(StopWatcher):
        tracker.run()


def assert_previous_snapshot() -> None:
    assert tracker.OUTPUT_PATH.read_text() == PREVIOUS


def assert_new_snapshot() -> None:
    assert list(json.loads(tracker.OUTPUT_PATH.read_text())["slots"]) == ["1"]


@pytest.mark.parametrize("damage", ["truncated", "blank"])
def test_incomplete_save_is_retried(
    save: Path, synthetic_save: bytes, monkeypatch: pytest.MonkeyPatch, damage: str
) -> None:
    partial = synthetic_save[:0x300000] if damage == "truncated" else bytes(len(synthetic_save))
    write_save(save, partial)

    def finish_writing() -> None:
        assert_previous_snapshot()
        write_save(save, synthetic_save)

    watch(monkeypatch, finish_writing)
    assert_new_snapshot()


@pytest.mark.parametrize("step", ["read_save_file", "build_report", "save_json"])
def test_failed_step_is_retried_for_unchanged_save(
    save: Path, synthetic_save: bytes, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    write_save(save, synthetic_save)
    original = getattr(tracker, step)
    monkeypatch.setattr(tracker, step, Mock(side_effect=PermissionError("in use")))

    def recover() -> None:
        assert_previous_snapshot()
        monkeypatch.setattr(tracker, step, original)

    watch(monkeypatch, recover)
    assert_new_snapshot()


def test_save_changed_during_read_is_retried(
    save: Path, synthetic_save: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_save(save, synthetic_save)
    original = tracker.read_save_file

    def read_while_game_writes(path: Path) -> bytes:
        data = original(path)
        os.utime(path, ns=(TIMESTAMP + 10**9, TIMESTAMP + 10**9))
        return data

    monkeypatch.setattr(tracker, "read_save_file", read_while_game_writes)

    def finish_writing() -> None:
        assert_previous_snapshot()
        monkeypatch.setattr(tracker, "read_save_file", original)

    watch(monkeypatch, finish_writing)
    assert_new_snapshot()


def test_missing_save_is_retried(
    save: Path, synthetic_save: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    def create_save() -> None:
        assert_previous_snapshot()
        write_save(save, synthetic_save)

    watch(monkeypatch, create_save)
    assert_new_snapshot()


def test_unchanged_save_is_read_once(
    save: Path, synthetic_save: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_save(save, synthetic_save)
    read = Mock(wraps=tracker.read_save_file)
    monkeypatch.setattr(tracker, "read_save_file", read)
    watch(monkeypatch, lambda: None, lambda: None)
    read.assert_called_once_with(save)


def test_repeated_error_is_logged_once(
    save: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    write_save(save, b"not a save")
    watch(monkeypatch, lambda: None, lambda: None)
    assert capsys.readouterr().out.count("Could not update") == 1
    assert_previous_snapshot()


def test_save_vanishing_during_discovery_is_retried(
    tmp_path: Path, synthetic_save: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "Sekiro" / "1" / "S0000.sl2"
    path.parent.mkdir(parents=True)
    write_save(path, synthetic_save)
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(save_reader, "active_steam_id64", lambda: None)
    monkeypatch.setattr(tracker.app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(tracker, "OUTPUT_PATH", tmp_path / "achievement_state.json")
    tracker.OUTPUT_PATH.write_text(PREVIOUS)
    exists = Path.exists

    def vanish_after_check(self: Path) -> bool:
        found = exists(self)
        if self == path:
            path.unlink()
        return found

    monkeypatch.setattr(Path, "exists", vanish_after_check)

    def restore_save() -> None:
        assert_previous_snapshot()
        monkeypatch.setattr(Path, "exists", exists)
        write_save(path, synthetic_save)

    watch(monkeypatch, restore_save)
    assert_new_snapshot()


def test_a_failed_account_record_is_logged_and_retried(
    save: Path,
    synthetic_save: bytes,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    owned = save.parent / "76561197960265729" / save.name
    owned.parent.mkdir()
    write_save(owned, synthetic_save)
    monkeypatch.setattr(tracker.app_settings, "save_path", lambda: owned)
    record = save.parent / account_materials.FILE_NAME
    original = account_materials.save_json
    monkeypatch.setattr(account_materials, "save_json", Mock(side_effect=PermissionError))

    def recover() -> None:
        assert_new_snapshot()
        assert not record.exists()
        monkeypatch.setattr(account_materials, "save_json", original)

    watch(monkeypatch, lambda: None, recover)
    assert record.exists()
    output = capsys.readouterr().out
    assert output.count("account_materials.json can't be saved") == 1

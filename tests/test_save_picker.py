import os
import threading
from collections.abc import Callable
from pathlib import Path
from unittest.mock import Mock

import pytest
import webview
from flask.testing import FlaskClient

from sekiro_tracker import app_settings, save_picker, save_reader, server
from sekiro_tracker.save_reader import MAX_SAVE_SIZE, is_sekiro_save, read_save_file


class Window:
    def __init__(self) -> None:
        self.answer: Callable[[], tuple[str, ...] | None] = lambda: None
        self.asked: list[dict] = []

    def create_file_dialog(self, **options: object) -> tuple[str, ...] | None:
        self.asked.append(options)
        return self.answer()


@pytest.fixture
def window(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Window:
    found = Window()
    monkeypatch.setattr(webview, "windows", [found])
    monkeypatch.setattr(save_picker.sys, "platform", "darwin")
    monkeypatch.setattr(app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return found


@pytest.fixture
def client() -> FlaskClient:
    return server.app.test_client()


def pick(client: FlaskClient) -> dict:
    client.post("/api/save-picker", json={})
    for thread in threading.enumerate():
        if "_choose" in thread.name:
            thread.join(10)
    return client.get("/api/save-picker").get_json()


def test_a_picked_save_is_used_at_once_and_never_written(
    window: Window, client: FlaskClient, tmp_path: Path, synthetic_save: bytes
) -> None:
    save = tmp_path / "S0000.sl2"
    save.write_bytes(synthetic_save)
    window.answer = lambda: (str(save),)
    assert pick(client) == {"open": False, "saved": True, "error": ""}
    assert app_settings.save_path() == save
    assert save.read_bytes() == synthetic_save


def test_canceling_changes_nothing(window: Window, client: FlaskClient) -> None:
    assert pick(client) == {"open": False, "saved": False, "error": ""}
    assert not app_settings.SETTINGS_PATH.exists()


@pytest.mark.parametrize(
    "wrong", ["text", "zeros", "cut short", "other game", "damaged", "too big", "folder", "gone"]
)
def test_a_file_that_is_not_a_sekiro_save_is_refused(
    window: Window, client: FlaskClient, tmp_path: Path, synthetic_save: bytes, wrong: str
) -> None:
    good, other = tmp_path / "S0000.sl2", tmp_path / "other.sl2"
    good.write_bytes(synthetic_save)
    assert app_settings.update({"savePath": str(good)}) is None
    contents = {
        "text": b"hello",
        "zeros": bytes(len(synthetic_save)),
        "cut short": synthetic_save[:0x300000],
        "other game": synthetic_save[:0x48] + bytes(8) + synthetic_save[0x50:],
        "damaged": synthetic_save[:-10] + b"\xff" * 10,
        "too big": synthetic_save,
    }
    if wrong in contents:
        other.write_bytes(contents[wrong])
        if wrong == "too big":
            os.truncate(other, MAX_SAVE_SIZE + 1)
    elif wrong == "folder":
        other.mkdir()
    window.answer = lambda: (str(other),)
    result = pick(client)
    assert (result["saved"], bool(result["error"])) == (False, True)
    assert str(tmp_path) not in result["error"]
    assert app_settings.save_path() == good


def test_a_chosen_file_is_read_once_and_only_up_to_the_limit(
    tmp_path: Path, synthetic_save: bytes, monkeypatch: pytest.MonkeyPatch
) -> None:
    save = tmp_path / "S0000.sl2"
    save.write_bytes(synthetic_save)
    os.truncate(save, MAX_SAVE_SIZE * 2)
    with pytest.raises(ValueError, match="too big"):
        read_save_file(save)
    assert not is_sekiro_save(save)
    os.truncate(save, MAX_SAVE_SIZE)
    opened = Mock(wraps=open)
    monkeypatch.setattr(save_reader, "open", opened, raising=False)
    assert is_sekiro_save(save)
    opened.assert_called_once()


def test_a_missing_file_is_described_without_its_path(
    client: FlaskClient, window: Window, tmp_path: Path
) -> None:
    reply = client.post("/api/settings", json={"savePath": str(tmp_path / "gone.sl2")})
    assert (reply.status_code, reply.get_json()) == (400, {"error": "That file couldn't be found"})


@pytest.mark.parametrize("exists", [True, False])
def test_it_opens_in_the_sekiro_folder_or_the_home_folder(
    window: Window, client: FlaskClient, tmp_path: Path, exists: bool
) -> None:
    if exists:
        (tmp_path / "Sekiro").mkdir()
    pick(client)
    assert window.asked[0]["directory"] == str(tmp_path / "Sekiro" if exists else Path.home())


def test_it_opens_once_and_works_again_after_a_failure(window: Window, client: FlaskClient) -> None:
    close = threading.Event()

    def fail() -> None:
        close.wait(10)
        raise RuntimeError

    window.answer = fail
    for _ in range(3):
        assert client.post("/api/save-picker", json={}).get_json()["open"] is True
    close.set()
    assert pick(client)["open"] is False
    asked = len(window.asked)
    window.answer = lambda: None
    assert pick(client) == {"open": False, "saved": False, "error": ""}
    assert len(window.asked) == asked + 1


def test_without_an_app_window_the_page_keeps_its_text_box(
    client: FlaskClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(webview, "windows", [])
    assert client.get("/api/settings").get_json()["canPickSave"] is False
    assert client.post("/api/save-picker", json={}).status_code == 409

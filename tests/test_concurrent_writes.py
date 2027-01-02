import json
import os
import threading
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path

import pytest
from werkzeug.serving import make_server

import sekiro_tracker
from sekiro_tracker import app_settings, characters, server, tracker
from sekiro_tracker.endings import ENDINGS

ACCOUNT = "76561197960265729"
REQ_A, REQ_B = [req.id for ending in ENDINGS for req in ending.requirements][:2]

BLANK = {"name": "", "endings": {}, "play_time": 1, "previous": [], "owed": []}
SLOTS = {slot: BLANK | {"id": f"id{slot}"} for slot in "01"}
RECORD = json.dumps({"claimed": True, "accounts": {ACCOUNT: {"slots": SLOTS}}})
FIRST, SECOND = [{"slot": slot, "character": f"id{slot}"} for slot in "01"]

Post = Callable[[str, dict], int]


@pytest.fixture
def post(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Post]:
    monkeypatch.setattr(server, "STATE_PATH", tmp_path / "state.json")
    monkeypatch.setattr(app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    save = tmp_path / ACCOUNT / "S0000.sl2"
    save.parent.mkdir()
    save.touch()
    monkeypatch.setattr(app_settings, "save_path", lambda: save)
    monkeypatch.setattr(server, "read_achievements", lambda id: None)
    snapshot = {
        "format": tracker.SNAPSHOT_FORMAT,
        "source": str(save),
        "account": ACCOUNT,
        "slots": {"0": {}, "1": {}},
    }
    server.STATE_PATH.write_text(json.dumps(snapshot))
    (tmp_path / characters.FILE_NAME).write_text(RECORD)
    httpd = make_server("127.0.0.1", 0, server.app, threaded=True)
    page = f"http://127.0.0.1:{httpd.server_port}"
    thread = threading.Thread(target=httpd.serve_forever, args=(0.01,))
    thread.start()

    def send(url: str, payload: dict) -> int:
        request = urllib.request.Request(
            f"{page}{url}",
            json.dumps(payload).encode(),
            {
                "Content-Type": "application/json",
                "Origin": page,
                "X-Tracker-Token": server.TOKEN,
            },
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status

    yield send
    httpd.shutdown()
    thread.join()
    httpd.server_close()


class WatchedLock:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.second_waiting_or_done = threading.Event()

    def __enter__(self) -> None:
        if not self.lock.acquire(blocking=False):
            self.second_waiting_or_done.set()
            self.lock.acquire()

    def __exit__(self, *args) -> None:
        self.lock.release()


def overlap(monkeypatch: pytest.MonkeyPatch, module, name: str, second: Callable) -> Callable:
    lock = WatchedLock()
    for locked in (sekiro_tracker, characters, app_settings):
        monkeypatch.setattr(locked, "STATE_LOCK", lock)
    original = getattr(module, name)
    executor = ThreadPoolExecutor(1)
    futures: list[Future] = []

    def run_second() -> None:
        try:
            second()
        finally:
            lock.second_waiting_or_done.set()

    def interrupted(*args, **kwargs):
        if not futures:
            futures.append(executor.submit(run_second))
            assert lock.second_waiting_or_done.wait(10)
        return original(*args, **kwargs)

    def finish() -> None:
        futures[0].result(10)
        executor.shutdown()

    monkeypatch.setattr(module, name, interrupted)
    return finish


def test_simultaneous_settings_both_survive(post: Post, monkeypatch: pytest.MonkeyPatch) -> None:
    second = {"refresh": "5"}
    finish = overlap(monkeypatch, app_settings, "save_json", lambda: post("/api/settings", second))
    assert post("/api/settings", {"theme": "dark"}) == 200
    finish()
    assert app_settings.load() == {"theme": "dark", "refresh": "5"}


@pytest.mark.parametrize(
    ("url", "second", "expected"),
    [
        ("/api/endings", FIRST | {"id": REQ_B, "checked": True}, {REQ_A: True, REQ_B: True}),
        ("/api/slot-names", FIRST | {"name": "Wolf"}, {REQ_A: True}),
        ("/api/slot-names", SECOND | {"name": "Owl"}, {REQ_A: True}),
    ],
    ids=["two-ticks", "tick-and-name", "two-characters"],
)
def test_simultaneous_character_edits_both_survive(
    post: Post, monkeypatch: pytest.MonkeyPatch, url: str, second: dict, expected: dict
) -> None:
    finish = overlap(monkeypatch, characters, "save_json", lambda: post(url, second))
    assert post("/api/endings", FIRST | {"id": REQ_A, "checked": True}) == 200
    finish()
    saved = json.loads((server.STATE_PATH.parent / characters.FILE_NAME).read_text())
    slots = saved["accounts"][ACCOUNT]["slots"]
    assert slots["0"]["endings"] == expected
    assert slots[second["slot"]]["name"] == second.get("name", "")


def test_reset_during_an_edit_is_not_undone(post: Post, monkeypatch: pytest.MonkeyPatch) -> None:
    assert post("/api/settings", {"theme": "dark"}) == 200
    finish = overlap(
        monkeypatch, app_settings, "save_json", lambda: post("/api/settings/reset", {})
    )
    assert post("/api/settings", {"refresh": "5"}) == 200
    finish()
    assert app_settings.load() == {}


def test_overlapping_writes_to_one_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "state.json"
    finish = overlap(
        monkeypatch, sekiro_tracker.json, "dump", lambda: sekiro_tracker.save_json(path, {"b": 2})
    )
    sekiro_tracker.save_json(path, {"a": 1})
    finish()
    assert json.loads(path.read_text()) == {"b": 2}
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("step", ["write", "replace"])
def test_failed_write_keeps_the_previous_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    path = tmp_path / "state.json"
    path.write_text('{"saved": true}')
    data: dict = {"saved": False}
    if step == "write":
        data["bad"] = object()
    else:

        def fail(*args) -> None:
            raise PermissionError("in use")

        monkeypatch.setattr(os, "replace", fail)
    with pytest.raises((TypeError, PermissionError)):
        sekiro_tracker.save_json(path, data)
    assert path.read_text() == '{"saved": true}'
    assert list(tmp_path.iterdir()) == [path]


EDITS = [
    (characters.FILE_NAME, RECORD, "/api/endings", FIRST | {"id": REQ_A, "checked": True}),
    (characters.FILE_NAME, RECORD, "/api/slot-names", FIRST | {"name": "Wolf"}),
    ("settings.json", '{"kept": true}', "/api/settings", {"theme": "dark"}),
]


def post_error(post: Post, url: str, payload: dict) -> str:
    with pytest.raises(urllib.error.HTTPError) as caught:
        post(url, payload)
    assert caught.value.code == 500
    return json.load(caught.value)["error"]


@pytest.mark.parametrize("content", ['{"kept": tr', "[]", ""], ids=["cut-off", "list", "empty"])
@pytest.mark.parametrize(("name", "good", "url", "payload"), EDITS)
def test_damaged_file_is_left_alone(
    post: Post, name: str, good: str, url: str, payload: dict, content: str
) -> None:
    file = server.STATE_PATH.with_name(name)
    file.write_text(content)
    assert file.name in post_error(post, url, payload)
    assert file.read_text() == content


@pytest.mark.parametrize("step", ["read", "write"])
@pytest.mark.parametrize(("name", "good", "url", "payload"), EDITS)
def test_locked_file_is_left_alone(
    post: Post,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    good: str,
    url: str,
    payload: dict,
    step: str,
) -> None:
    file = server.STATE_PATH.with_name(name)
    file.write_text(good)

    def guarded_open(name, mode="r", *args, **kwargs):
        if Path(name) == file and step == "read":
            raise PermissionError(13, "in use", str(name))
        return open(name, mode, *args, **kwargs)

    def guarded_replace(source, target) -> None:
        raise PermissionError(13, "in use", str(target))

    monkeypatch.setattr(sekiro_tracker, "open", guarded_open, raising=False)
    if step == "write":
        monkeypatch.setattr(os, "replace", guarded_replace)
    error = post_error(post, url, payload)
    assert "read" in error
    assert str(file.parent) not in error
    assert file.read_text() == good


def test_reset_recovers_damaged_settings(post: Post) -> None:
    app_settings.SETTINGS_PATH.write_text("{")
    assert app_settings.load() == {}
    assert "Reset all settings" in post_error(post, "/api/settings", {"theme": "dark"})
    assert post("/api/settings/reset", {}) == 200
    assert post("/api/settings", {"theme": "dark"}) == 200
    assert app_settings.load() == {"theme": "dark"}

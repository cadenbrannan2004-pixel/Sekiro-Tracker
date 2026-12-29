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
from sekiro_tracker import app_settings, server
from sekiro_tracker.boss_map import MANUAL_IDS
from sekiro_tracker.endings import ENDINGS

ACCOUNT = "76561197960265729"
BOSS_A, BOSS_B = sorted(MANUAL_IDS)[:2]
REQ_A, REQ_B = [req.id for ending in ENDINGS for req in ending.requirements][:2]

Post = Callable[[str, dict], int]


@pytest.fixture
def post(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Post]:
    for key in ("STATE_PATH", "SLOT_NAMES_PATH", "BOSS_STATE_PATH", "ENDING_STATE_PATH"):
        monkeypatch.setattr(server, key, tmp_path / f"{key}.json")
    monkeypatch.setattr(app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(app_settings, "save_path", lambda: tmp_path / ACCOUNT / "S0000.sl2")
    server.STATE_PATH.write_text('{"slots": {"0": {}, "1": {}}}')
    httpd = make_server("127.0.0.1", 0, server.app, threaded=True)
    thread = threading.Thread(target=httpd.serve_forever, args=(0.01,))
    thread.start()

    def send(url: str, payload: dict) -> int:
        request = urllib.request.Request(
            f"http://127.0.0.1:{httpd.server_port}{url}", json.dumps(payload).encode()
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
    for locked in (sekiro_tracker, server, app_settings):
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


@pytest.mark.parametrize(
    ("module", "path", "url", "first", "second", "expected"),
    [
        (
            server,
            "ENDING_STATE_PATH",
            "/api/endings",
            {"id": REQ_A, "checked": True},
            {"id": REQ_B, "checked": True},
            {REQ_A: True, REQ_B: True},
        ),
        (
            server,
            "BOSS_STATE_PATH",
            "/api/bosses",
            {"id": BOSS_A, "checked": True},
            {"id": BOSS_B, "checked": True},
            {ACCOUNT: {BOSS_A: True, BOSS_B: True}},
        ),
        (
            server,
            "SLOT_NAMES_PATH",
            "/api/slot-names",
            {"slot": "0", "name": "Wolf"},
            {"slot": "1", "name": "Owl"},
            {"0": "Wolf", "1": "Owl"},
        ),
        (
            app_settings,
            "SETTINGS_PATH",
            "/api/settings",
            {"theme": "dark"},
            {"refresh": "5"},
            {"theme": "dark", "refresh": "5"},
        ),
    ],
    ids=["endings", "bosses", "slot-names", "settings"],
)
def test_simultaneous_edits_both_survive(
    post: Post,
    monkeypatch: pytest.MonkeyPatch,
    module,
    path: str,
    url: str,
    first: dict,
    second: dict,
    expected: dict,
) -> None:
    finish = overlap(monkeypatch, module, "save_json", lambda: post(url, second))
    assert post(url, first) == 200
    finish()
    assert json.loads(getattr(module, path).read_text()) == expected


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
    (server, "ENDING_STATE_PATH", "/api/endings", {"id": REQ_A, "checked": True}),
    (server, "BOSS_STATE_PATH", "/api/bosses", {"id": BOSS_A, "checked": True}),
    (server, "SLOT_NAMES_PATH", "/api/slot-names", {"slot": "0", "name": "Wolf"}),
    (app_settings, "SETTINGS_PATH", "/api/settings", {"theme": "dark"}),
]


def post_error(post: Post, url: str, payload: dict) -> str:
    with pytest.raises(urllib.error.HTTPError) as caught:
        post(url, payload)
    assert caught.value.code == 500
    return json.load(caught.value)["error"]


@pytest.mark.parametrize("content", ['{"kept": tr', "[]", ""], ids=["cut-off", "list", "empty"])
@pytest.mark.parametrize(("module", "path", "url", "payload"), EDITS)
def test_damaged_file_is_left_alone(
    post: Post, module, path: str, url: str, payload: dict, content: str
) -> None:
    file = getattr(module, path)
    file.write_text(content)
    assert file.name in post_error(post, url, payload)
    assert file.read_text() == content


@pytest.mark.parametrize("step", ["read", "write"])
@pytest.mark.parametrize(("module", "path", "url", "payload"), EDITS)
def test_locked_file_is_left_alone(
    post: Post,
    monkeypatch: pytest.MonkeyPatch,
    module,
    path: str,
    url: str,
    payload: dict,
    step: str,
) -> None:
    file = getattr(module, path)
    file.write_text('{"kept": true}')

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
    assert file.read_text() == '{"kept": true}'


def test_reset_recovers_damaged_settings(post: Post) -> None:
    app_settings.SETTINGS_PATH.write_text("{")
    assert app_settings.load() == {}
    assert "Reset all settings" in post_error(post, "/api/settings", {"theme": "dark"})
    assert post("/api/settings/reset", {}) == 200
    assert post("/api/settings", {"theme": "dark"}) == 200
    assert app_settings.load() == {"theme": "dark"}

import io
import json
import threading
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock

import pytest
from flask.testing import FlaskClient

from sekiro_tracker import server, updater

NEWER = "v99.0.0"


def release(tag: object = NEWER, **changes: object) -> dict:
    asset = {
        "name": updater.ASSET_NAME,
        "browser_download_url": f"{updater.DOWNLOADS}{NEWER}/{updater.ASSET_NAME}",
        "digest": "sha256:" + "a" * 64,
    }
    return {
        "tag_name": tag,
        "assets": [asset | changes],
        "body": "<script>",
        "html_url": "http://x",
    }


@pytest.fixture
def github(monkeypatch: pytest.MonkeyPatch) -> Mock:
    request = Mock(side_effect=OSError("offline"))
    monkeypatch.setattr(updater, "FROZEN", True)
    monkeypatch.setattr(updater, "_open", request)
    return request


def answer(github: Mock, body: object) -> None:
    data = body if isinstance(body, bytes) else json.dumps(body).encode()
    github.side_effect = lambda *_args, **_kwargs: io.BytesIO(data)


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[FlaskClient]:
    monkeypatch.setattr(server, "_update", {"status": "source"})
    monkeypatch.setattr(server, "_checked_at", None)
    monkeypatch.setattr(server, "_installing", threading.Lock())
    monkeypatch.setattr(server.threading, "Timer", Mock())
    yield server.app.test_client()


@pytest.mark.parametrize(
    ("tag", "status"),
    [(NEWER, "available"), (f"v{updater.VERSION}", "current"), ("v0.3.0", "current")],
)
def test_newer_same_and_older(github: Mock, tag: str, status: str) -> None:
    answer(github, release(tag))
    assert updater.check()["status"] == status


@pytest.mark.parametrize("tag", ["v2.10.0", "v2.0.10", "v10.0.0"])
def test_versions_compare_as_numbers(
    github: Mock, monkeypatch: pytest.MonkeyPatch, tag: str
) -> None:
    monkeypatch.setattr(updater, "VERSION", "2.0.9")
    asset = {"browser_download_url": f"{updater.DOWNLOADS}{tag}/{updater.ASSET_NAME}"}
    answer(github, release(tag, **asset))
    assert updater.check()["status"] == "available"


def test_an_available_update_links_only_to_this_repository(github: Mock) -> None:
    answer(github, release())
    update = updater.check()
    assert update["page"] == f"{updater.RELEASES}tag/{NEWER}"
    assert update["url"] == f"{updater.RELEASES}download/{NEWER}/{updater.ASSET_NAME}"


@pytest.mark.parametrize(
    "body",
    [
        b"",
        b"<html>",
        b"[]",
        {},
        {"message": "API rate limit exceeded"},
        release() | {"draft": True},
        release() | {"prerelease": True},
        release("v99"),
        release("v99.0.0-beta"),
        release("v99.0.0/../../x"),
        release('v9.0.0"><img src=x>'),
        release(None),
        {"tag_name": NEWER},
        {"tag_name": NEWER, "assets": []},
        release(name="Other.exe"),
        release(digest=None),
        release(digest="sha256:abc"),
        release(digest="md5:" + "a" * 64),
        release(browser_download_url="https://example.com/SekiroTracker.exe"),
        release(browser_download_url=f"{updater.DOWNLOADS}../../../other/x/{updater.ASSET_NAME}"),
        release(browser_download_url=f"{updater.DOWNLOADS}v98.0.0/{updater.ASSET_NAME}"),
    ],
)
def test_unusable_release_data_is_a_failed_check(github: Mock, body: object) -> None:
    answer(github, body)
    assert updater.check() == {"status": "failed"}


def test_no_connection_is_a_failed_check(github: Mock) -> None:
    assert updater.check() == {"status": "failed"}


def test_source_runs_never_ask_github(github: Mock, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(updater, "FROZEN", False)
    assert updater.check() == {"status": "source"}
    github.assert_not_called()


def test_the_request_says_nothing_about_the_player(github: Mock) -> None:
    updater.check()
    github.assert_called_once_with(updater.LATEST_RELEASE, 5)


def test_page_gets_only_what_it_shows(client: FlaskClient, github: Mock) -> None:
    answer(github, release())
    assert client.get("/api/update").get_json() == {
        "current": updater.VERSION,
        "status": "available",
        "latest": NEWER,
        "page": f"{updater.RELEASES}tag/{NEWER}",
        "fix": None,
    }


def test_checks_are_limited_but_a_failure_can_be_retried(client: FlaskClient, github: Mock) -> None:
    for _ in range(2):
        assert client.get("/api/update").get_json()["status"] == "failed"
    assert github.call_count == 2
    answer(github, release("v0.0.1"))
    for _ in range(3):
        assert client.get("/api/update").get_json()["status"] == "current"
    assert github.call_count == 3


def test_a_failed_check_keeps_the_known_update(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    install = Mock()
    monkeypatch.setattr(updater, "install", install)
    answer(github, release())
    client.get("/api/update")
    monkeypatch.setattr(server, "RECHECK_SECONDS", 0)
    github.side_effect = OSError("offline")
    assert client.get("/api/update").get_json()["status"] == "failed"
    assert client.post("/api/update", json={"version": NEWER}).status_code == 200
    install.assert_called_once()


@pytest.mark.parametrize("payload", [{}, {"version": "v98.0.0"}, {"version": None}])
def test_only_the_version_shown_is_installed(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch, payload: dict
) -> None:
    install = Mock()
    monkeypatch.setattr(updater, "install", install)
    assert client.post("/api/update", json=payload).status_code == 409
    answer(github, release())
    client.get("/api/update")
    assert client.post("/api/update", json=payload).status_code == 409
    install.assert_not_called()


def test_a_double_click_and_a_check_leave_the_running_install_alone(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    started, finish = threading.Event(), threading.Event()
    installed = []

    def install(update: dict) -> None:
        started.set()
        assert finish.wait(10)
        installed.append(update["version"])

    monkeypatch.setattr(updater, "install", install)
    monkeypatch.setattr(server, "RECHECK_SECONDS", 0)
    answer(github, release())
    client.get("/api/update")

    def post():
        return server.app.test_client().post("/api/update", json={"version": NEWER})

    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(post)
        assert started.wait(10)
        assert post().status_code == 409
        answer(github, release("v100.0.0"))
        assert client.get("/api/update").get_json()["latest"] == NEWER
        finish.set()
        assert first.result(10).status_code == 200
    assert installed == [NEWER]
    assert post().status_code == 409


def test_a_check_in_progress_cannot_replace_the_version_being_installed(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    answer(github, release())
    client.get("/api/update")
    monkeypatch.setattr(server, "RECHECK_SECONDS", 0)
    checking, answered = threading.Event(), threading.Event()

    def slow(*_args, **_kwargs):
        checking.set()
        assert answered.wait(10)
        return io.BytesIO(json.dumps(release("v100.0.0")).encode())

    github.side_effect = slow
    installed = []

    def install(update: dict) -> None:
        installed.append(update["version"])
        answered.set()
        assert late.result(10).get_json()["latest"] == NEWER

    monkeypatch.setattr(updater, "install", install)
    with ThreadPoolExecutor(1) as pool:
        late = pool.submit(lambda: server.app.test_client().get("/api/update"))
        assert checking.wait(10)
        assert client.post("/api/update", json={"version": NEWER}).status_code == 200
    assert installed == [NEWER]
    assert server._update["version"] == NEWER


def test_another_copy_updating_is_explained(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(updater, "install", Mock(side_effect=updater.AlreadyRunning("busy")))
    answer(github, release())
    client.get("/api/update")
    for _ in range(2):
        response = client.post("/api/update", json={"version": NEWER})
        assert (response.status_code, response.get_json()) == (409, {"error": "busy"})


PAGE = {"Origin": "http://localhost", "X-Tracker-Token": server.TOKEN}


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Origin": "http://localhost"},
        {"X-Tracker-Token": server.TOKEN},
        PAGE | {"X-Tracker-Token": "guess"},
        PAGE | {"X-Tracker-Token": "gu\u00e9ss"},
        PAGE | {"Origin": "https://example.com"},
        PAGE | {"Origin": "http://localhost:81"},
        PAGE | {"Origin": "null"},
        PAGE | {"Host": "example.com", "Origin": "http://example.com"},
        PAGE | {"Content-Type": "text/plain"},
    ],
)
def test_other_web_pages_cannot_change_anything(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch, headers: dict
) -> None:
    install = Mock()
    monkeypatch.setattr(updater, "install", install)
    answer(github, release())
    client.get("/api/update")
    outside = FlaskClient(server.app, server.app.response_class)
    urls = [rule.rule for rule in server.app.url_map.iter_rules() if "POST" in (rule.methods or ())]
    assert len(urls) == 10
    sent = {"Content-Type": "application/json"} | headers
    for url in urls:
        response = outside.post(url, data=json.dumps({"version": NEWER}), headers=sent)
        assert response.status_code == 403
    install.assert_not_called()


def test_a_renamed_host_reads_nothing(client: FlaskClient) -> None:
    for url in ("/", "/api/state", "/app.js"):
        assert client.get(url, headers={"Host": "example.com"}).status_code == 403
    assert client.get("/", headers={"Host": "127.0.0.1:5000"}).status_code == 200


def test_a_failed_rollback_shows_the_fix_and_stops_updates(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    failed = updater.RollbackFailed(tmp_path / updater.ASSET_NAME)
    install = Mock(side_effect=failed)
    monkeypatch.setattr(updater, "install", install)
    monkeypatch.setattr(server, "RECHECK_SECONDS", 0)
    answer(github, release())
    client.get("/api/update")
    response = client.post("/api/update", json={"version": NEWER})
    assert response.status_code == 500
    assert response.get_json() == {
        "current": updater.VERSION,
        "status": "stuck",
        "latest": NEWER,
        "page": f"{updater.RELEASES}tag/{NEWER}",
        "fix": {
            "folder": str(tmp_path),
            "app": "SekiroTracker.exe",
            "backup": "SekiroTracker.exe.old",
        },
    }
    assert client.get("/api/update").get_json() == response.get_json()
    assert client.post("/api/update", json={"version": NEWER}).status_code == 409
    install.assert_called_once()


def test_a_failed_install_can_be_tried_again(
    client: FlaskClient, github: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(updater, "install", Mock(side_effect=[ValueError("bad download"), None]))
    answer(github, release())
    client.get("/api/update")
    response = client.post("/api/update", json={"version": NEWER})
    assert response.status_code == 500
    assert "bad download" in response.get_json()["error"]
    assert client.post("/api/update", json={"version": NEWER}).status_code == 200

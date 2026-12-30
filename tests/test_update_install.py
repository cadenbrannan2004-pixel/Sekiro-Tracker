import hashlib
import subprocess
import sys
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from sekiro_tracker import updater

OLD, NEW = b"the good old version", b"the new version" * 1000

CHILD = """
import os, subprocess, sys
from pathlib import Path
from unittest.mock import Mock
from sekiro_tracker import updater

exe, url, sha, crash = Path(sys.argv[1]), *sys.argv[2:]
sys.executable = str(exe)
updater.STARTED = updater._identity(exe)
running = Mock(**{"wait.side_effect": subprocess.TimeoutExpired("app", 3)})
subprocess.Popen = Mock(return_value=running)
rename = Path.rename

def rename_then_crash(self, target):
    rename(self, target)
    if crash and Path(target).suffix == ".old":
        os._exit(9)

Path.rename = rename_then_crash
try:
    updater.install({"url": url, "sha256": sha})
except Exception as exc:
    print(exc)
    sys.exit(1)
"""


class App:
    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.exe = root / updater.ASSET_NAME
        self.old = root / f"{updater.ASSET_NAME}.old"
        self.exe.write_bytes(OLD)
        self.download = root.parent / "download"
        self.download.write_bytes(NEW)
        self.launch = Mock()
        self.launch.return_value.wait.side_effect = subprocess.TimeoutExpired("app", 3)
        self.monkeypatch = monkeypatch
        monkeypatch.setattr(sys, "executable", str(self.exe))
        monkeypatch.setattr(subprocess, "Popen", self.launch)
        self.restart()

    def restart(self) -> None:
        self.monkeypatch.setattr(updater, "STARTED", updater._identity(self.exe))

    def update(self, url: str = "", data: bytes = NEW) -> dict:
        return {
            "url": url or self.download.as_uri(),
            "sha256": hashlib.sha256(data).hexdigest(),
        }

    def files(self) -> dict[str, bytes]:
        found = {path.name: path.read_bytes() for path in self.exe.parent.iterdir()}
        found.pop(f"{updater.ASSET_NAME}.lock", None)
        return found

    def child(self, url: str = "", crash: str = "") -> subprocess.Popen:
        args = [PYTHON, "-c", CHILD, str(self.exe), *self.update(url).values(), crash]
        return REAL_POPEN(args, stdout=subprocess.PIPE, text=True, cwd=ROOT)


PYTHON, REAL_POPEN = sys.executable, subprocess.Popen
ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> App:
    folder = tmp_path / "app"
    folder.mkdir()
    return App(folder, monkeypatch)


class SlowDownload:
    def __init__(self) -> None:
        self.half_sent, self.finish = threading.Event(), threading.Event()
        slow = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                self.send_response(200)
                self.send_header("Content-Length", str(len(NEW)))
                self.end_headers()
                self.wfile.write(NEW[:100])
                self.wfile.flush()
                slow.half_sent.set()
                slow.finish.wait(20)
                self.wfile.write(NEW[100:])

            def log_message(self, format: str, *args) -> None:
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}/"
        threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True).start()


@pytest.fixture
def slow() -> Iterator[SlowDownload]:
    download = SlowDownload()
    yield download
    download.finish.set()
    download.server.shutdown()
    download.server.server_close()


@pytest.mark.parametrize("failure", ["denied", "closes at once"])
def test_a_failed_launch_puts_the_old_version_back(app: App, failure: str) -> None:
    for _ in range(2):
        if failure == "denied":
            app.launch.side_effect = PermissionError(13, "Access is denied")
        else:
            app.launch.return_value.wait.side_effect = [1]
        with pytest.raises((OSError, ValueError)):
            updater.install(app.update())
        assert app.files() == {app.exe.name: OLD}
    app.launch.side_effect = None
    app.launch.return_value.wait.side_effect = subprocess.TimeoutExpired("app", 3)
    updater.install(app.update())
    assert app.files() == {app.exe.name: NEW, app.old.name: OLD}
    assert app.launch.call_args.kwargs["env"]["PYINSTALLER_RESET_ENVIRONMENT"] == "1"


def test_the_backup_goes_only_after_the_new_version_started(app: App) -> None:
    updater.install(app.update())
    updater.remove_leftover()
    with pytest.raises(ValueError, match="already updated"):
        updater.install(app.update())
    assert app.files() == {app.exe.name: NEW, app.old.name: OLD}
    app.restart()
    updater.remove_leftover()
    assert app.files() == {app.exe.name: NEW}


def test_cleanup_deletes_only_what_the_updater_made(app: App) -> None:
    mine = app.exe.with_name(f"{app.exe.name}.update-abcd1234.new")
    others = [app.exe.with_name(f"{app.exe.name}{end}") for end in (".new", ".mine.new", ".bak")]
    for path in (mine, app.old, *others):
        path.write_bytes(b"x")
    updater.remove_leftover()
    assert set(app.files()) == {app.exe.name, *(path.name for path in others)}


def test_a_bad_checksum_leaves_nothing_behind(app: App) -> None:
    with pytest.raises(ValueError, match="checksum"):
        updater.install(app.update(data=b"something else"))
    assert app.files() == {app.exe.name: OLD}
    app.launch.assert_not_called()


@pytest.mark.parametrize("limit", ["MAX_BYTES", "MAX_SECONDS"])
def test_an_endless_download_is_stopped(app: App, limit: str) -> None:
    app.monkeypatch.setattr(updater, limit, -1)
    with pytest.raises(ValueError, match="too (big|long)"):
        updater.install(app.update())
    assert app.files() == {app.exe.name: OLD}


def test_two_copies_at_once_and_cleanup_during_an_install(app: App, slow: SlowDownload) -> None:
    first = app.child(slow.url)
    assert slow.half_sent.wait(20)
    during = app.files()
    assert len(during) == 2
    app.monkeypatch.setattr(updater, "CLEANUP_TRIES", 1)
    updater.remove_leftover()
    assert app.files() == during
    second = app.child()
    assert "already running" in second.communicate(timeout=20)[0]
    assert app.files() == during
    slow.finish.set()
    assert first.wait(20) == 0
    assert app.files() == {app.exe.name: NEW, app.old.name: OLD}


def test_a_copy_that_dies_while_downloading_frees_the_update(app: App, slow: SlowDownload) -> None:
    first = app.child(slow.url)
    assert slow.half_sent.wait(20)
    first.kill()
    first.wait(20)
    updater.remove_leftover()
    assert app.files() == {app.exe.name: OLD}
    updater.install(app.update())
    assert app.exe.read_bytes() == NEW


@pytest.mark.parametrize("next_step", ["install", "cleanup"])
def test_a_crash_between_the_two_renames_is_repaired(app: App, next_step: str) -> None:
    assert app.child(crash="crash").wait(20) == 9
    assert not app.exe.exists()
    assert app.old.read_bytes() == OLD
    if next_step == "install":
        updater.install(app.update())
        assert app.files() == {app.exe.name: NEW, app.old.name: OLD}
    else:
        updater.remove_leftover()
        assert app.files() == {app.exe.name: OLD}


def test_redirects_must_stay_on_https() -> None:
    redirects: Any = updater._SecureRedirects()
    request = updater.urllib.request.Request("https://github.com/x")
    for url in ("http://github.com/x", "ftp://github.com/x", "file:///etc/hosts"):
        with pytest.raises(OSError):
            redirects.redirect_request(request, None, 302, "Found", {}, url)
    assert redirects.redirect_request(
        request, None, 302, "Found", {}, "https://release-assets.githubusercontent.com/x"
    )

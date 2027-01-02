import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path
from typing import BinaryIO

if sys.platform == "win32":
    import msvcrt
else:
    import fcntl

VERSION = "2.0.0"
LATEST_RELEASE = (
    "https://api.github.com/repos/cadenbrannan2004-pixel/Sekiro-Tracker/releases/latest"
)
RELEASES = "https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/releases/"
DOWNLOADS = RELEASES + "download/"
ASSET_NAME = "SekiroTracker.exe"
FROZEN = getattr(sys, "frozen", False)
MAX_BYTES = 200 * 1024 * 1024
MAX_SECONDS = 15 * 60
CLEANUP_TRIES = 10


class AlreadyRunning(Exception):
    pass


class RollbackFailed(Exception):
    def __init__(self, exe: Path) -> None:
        super().__init__("The old version couldn't be put back")
        self.fix = {"folder": str(exe.parent), "app": exe.name, "backup": _backup(exe).name}


class _SecureRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.lower().startswith("https://"):
            raise urllib.error.URLError("The download was sent to an address that isn't secure")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_opener = urllib.request.build_opener(_SecureRedirects)


def _open(url: str, timeout: int):
    return _opener.open(url, timeout=timeout)


def _identity(exe: Path) -> tuple[int, ...]:
    stat = exe.stat()
    return stat.st_size, stat.st_mtime_ns


STARTED = _identity(Path(sys.executable)) if FROZEN else None


def _parse(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in tag.removeprefix("v").split("."))


def _read_release(release: dict) -> dict:
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("not a full release")
    tag = release["tag_name"]
    if not re.fullmatch(r"v[0-9]{1,6}(\.[0-9]{1,6}){2}", tag):
        raise ValueError("unexpected version")
    if _parse(tag) <= _parse(VERSION):
        return {"status": "current"}
    asset = next(a for a in release["assets"] if a["name"] == ASSET_NAME)
    url, digest = asset["browser_download_url"], asset["digest"]
    if url != f"{DOWNLOADS}{tag}/{ASSET_NAME}" or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("unexpected download")
    return {
        "status": "available",
        "version": tag,
        "page": f"{RELEASES}tag/{tag}",
        "url": url,
        "sha256": digest.removeprefix("sha256:"),
    }


def check() -> dict:
    if not FROZEN:
        return {"status": "source"}
    try:
        with _open(LATEST_RELEASE, 5) as res:
            return _read_release(json.loads(res.read(1 << 20)))
    except Exception:
        return {"status": "failed"}


def lock_file(file: BinaryIO) -> None:
    file.seek(0)
    if sys.platform == "win32":
        msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)


@contextmanager
def _only_one(exe: Path) -> Iterator[None]:
    with open(exe.with_name(exe.name + ".lock"), "ab") as file:
        try:
            lock_file(file)
        except OSError as exc:
            raise AlreadyRunning("An update is already running in another copy of the app") from exc
        yield


def _backup(exe: Path) -> Path:
    return exe.with_name(exe.name + ".old")


def _downloads(exe: Path) -> list[Path]:
    name = re.compile(re.escape(exe.name) + r"\.update-[a-z0-9_]{8}\.new")
    return [path for path in exe.parent.iterdir() if name.fullmatch(path.name)]


def _move(source: Path, target: Path) -> None:
    for wait in (0.1, 0.2, 0.5, 1, 0):
        try:
            source.rename(target)
            return
        except PermissionError:
            if not wait:
                raise
            time.sleep(wait)


def _tidy(exe: Path) -> bool:
    old = _backup(exe)
    if old.exists() and not exe.exists():
        try:
            _move(old, exe)
        except OSError as exc:
            raise RollbackFailed(exe) from exc
    if _identity(exe) != STARTED:
        return False
    old.unlink(missing_ok=True)
    for path in _downloads(exe):
        path.unlink(missing_ok=True)
    return True


def _download(update: dict, new: Path) -> None:
    deadline = time.monotonic() + MAX_SECONDS
    size = 0
    with _open(update["url"], 30) as res, open(new, "r+b") as file:
        while chunk := res.read1(1 << 16):
            size += len(chunk)
            if size > MAX_BYTES:
                raise ValueError("The download is too big, so it was stopped")
            if time.monotonic() > deadline:
                raise ValueError("The download took too long, so it was stopped")
            file.write(chunk)
        file.flush()
        os.fsync(file.fileno())
        file.seek(0)
        if hashlib.file_digest(file, "sha256").hexdigest() != update["sha256"]:
            raise ValueError("The download failed its safety check, so it was deleted")


def _launch(exe: Path) -> None:
    process = subprocess.Popen(
        [str(exe)], env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"}
    )
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        return
    raise ValueError("The new version closed as soon as it started")


def _swap(exe: Path, new: Path) -> None:
    old = _backup(exe)
    _move(exe, old)
    try:
        _move(new, exe)
        _launch(exe)
    except Exception:
        try:
            with suppress(FileNotFoundError):
                _move(exe, new)
            _move(old, exe)
        except OSError as exc:
            raise RollbackFailed(exe) from exc
        raise


def install(update: dict) -> None:
    exe = Path(sys.executable)
    with _only_one(exe):
        if not _tidy(exe):
            raise ValueError(
                "The app file changed while this copy was open. If another copy says an update failed, "
                "follow its steps first. Otherwise, close this copy and open the app again"
            )
        handle, name = tempfile.mkstemp(".new", f"{exe.name}.update-", exe.parent)
        os.close(handle)
        new = Path(name)
        try:
            _download(update, new)
            _swap(exe, new)
        finally:
            try:
                new.unlink(missing_ok=True)
            except OSError:
                pass


def remove_leftover() -> None:
    exe = Path(sys.executable)
    if not _backup(exe).exists() and not _downloads(exe):
        return
    for _ in range(CLEANUP_TRIES):
        try:
            with _only_one(exe):
                _tidy(exe)
            return
        except (AlreadyRunning, RollbackFailed, OSError):
            time.sleep(1)

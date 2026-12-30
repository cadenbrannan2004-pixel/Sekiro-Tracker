import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

VERSION = "2.0.0"
LATEST_RELEASE = (
    "https://api.github.com/repos/cadenbrannan2004-pixel/Sekiro-Tracker/releases/latest"
)
RELEASES = "https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/releases/"
DOWNLOADS = RELEASES + "download/"
ASSET_NAME = "SekiroTracker.exe"
FROZEN = getattr(sys, "frozen", False)


def _parse(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in tag.removeprefix("v").split("."))


def _read_release(release: dict) -> dict:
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
        with urllib.request.urlopen(LATEST_RELEASE, timeout=5) as res:
            return _read_release(json.loads(res.read(1 << 20)))
    except Exception:
        return {"status": "failed"}


def install(update: dict) -> None:
    exe = Path(sys.executable)
    new = exe.with_name(exe.name + ".new")
    old = exe.with_name(exe.name + ".old")

    sha = hashlib.sha256()
    with urllib.request.urlopen(update["url"], timeout=60) as res, open(new, "wb") as f:
        while chunk := res.read(1 << 16):
            sha.update(chunk)
            f.write(chunk)
    if sha.hexdigest() != update["sha256"]:
        new.unlink()
        raise ValueError(
            "The download didn't match GitHub's checksum, so it was discarded"
        )

    old.unlink(missing_ok=True)
    exe.rename(old)
    try:
        new.rename(exe)
    except OSError:
        old.rename(exe)
        raise

    subprocess.Popen(
        [str(exe)], env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"}
    )


def remove_leftover() -> None:
    for suffix in (".old", ".new"):
        try:
            Path(sys.executable + suffix).unlink(missing_ok=True)
        except OSError:
            pass

import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

VERSION = "2.0.0"
LATEST_RELEASE = (
    "https://api.github.com/repos/cadenbrannan2004-pixel/Sekiro-Tracker/releases/latest"
)
ASSET_NAME = "SekiroTracker.exe"
FROZEN = getattr(sys, "frozen", False)


def _parse(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in tag.lstrip("v").split("."))


def check() -> dict | None:
    if not FROZEN:
        return None
    try:
        with urllib.request.urlopen(LATEST_RELEASE, timeout=5) as res:
            release = json.load(res)
        if _parse(release["tag_name"]) <= _parse(VERSION):
            return None
        asset = next(a for a in release["assets"] if a["name"] == ASSET_NAME)
        return {
            "version": release["tag_name"],
            "url": asset["browser_download_url"],
            "sha256": asset["digest"].removeprefix("sha256:"),
        }
    except (
        Exception
    ):
        return None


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
    try:
        Path(sys.executable + ".old").unlink(missing_ok=True)
    except OSError:
        pass

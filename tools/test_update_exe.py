import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from sekiro_tracker import updater


def stand_in() -> None:
    exe = Path(sys.executable)
    if "UPDATE_TEST" in os.environ:
        updater.remove_leftover()
        (exe.parent / "started").write_text(str(updater._backup(exe).exists()))
        time.sleep(5)
        return
    os.environ["UPDATE_TEST"] = "1"
    results = []
    for name in ("broken", "good"):
        file = exe.parent / name
        update = {"url": file.as_uri(), "sha256": hashlib.sha256(file.read_bytes()).hexdigest()}
        try:
            updater.install(update)
            results.append("installed")
        except Exception as exc:
            print(exc)
            unchanged = updater._identity(exe) == updater.STARTED
            results.append("put back" if unchanged and not updater._backup(exe).exists() else "lost")
    (exe.parent / "results").write_text(json.dumps(results))


def main(built: Path) -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
        folder = Path(name)
        exe = folder / built.name
        shutil.copy2(built, exe)
        shutil.copy(built, folder / "good")
        (folder / "broken").write_bytes(b"this is not an app")
        before = updater._identity(exe)
        subprocess.run([exe], check=True, timeout=120)
        assert json.loads((folder / "results").read_text()) == ["put back", "installed"]
        deadline = time.monotonic() + 60
        while not (folder / "started").exists() and time.monotonic() < deadline:
            time.sleep(0.2)
        assert (folder / "started").read_text() == "False", "the old version was not removed"
        assert updater._identity(exe) != before
        assert not updater._downloads(exe)
        time.sleep(6)
    print("update exe ok")


if __name__ == "__main__":
    if updater.FROZEN:
        stand_in()
    else:
        main(Path(sys.argv[1]).resolve())

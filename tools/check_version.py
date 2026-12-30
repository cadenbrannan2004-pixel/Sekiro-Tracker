import sys
import tomllib

from sekiro_tracker import PROJECT_ROOT, updater


def find_versions() -> dict[str, str]:
    project = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]
    lock = tomllib.loads((PROJECT_ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked = next(p["version"] for p in lock["package"] if p["name"] == project["name"])
    return {
        "pyproject.toml": project["version"],
        "uv.lock": locked,
        "sekiro_tracker/updater.py": updater.VERSION,
    }


def check(versions: dict[str, str], tag: str | None = None) -> None:
    found = {**versions, **({"tag": tag} if tag is not None else {})}
    expected = {name: f"v{updater.VERSION}" if name == "tag" else updater.VERSION for name in found}
    if found != expected:
        raise SystemExit(f"Versions do not match: {found}")


if __name__ == "__main__":
    check(find_versions(), *sys.argv[1:2])
    print("versions ok:", updater.VERSION)

import pytest

from sekiro_tracker import updater
from tools.check_version import check, find_versions


def test_versions_match() -> None:
    check(find_versions())
    check(find_versions(), f"v{updater.VERSION}")


@pytest.mark.parametrize("name", ["pyproject.toml", "uv.lock", "sekiro_tracker/updater.py"])
def test_one_different_version_fails(name: str) -> None:
    with pytest.raises(SystemExit, match="do not match"):
        check({**find_versions(), name: "0.0.1"})


@pytest.mark.parametrize("tag", ["v0.0.1", updater.VERSION, f"v{updater.VERSION}-beta", "v", ""])
def test_wrong_tag_fails(tag: str) -> None:
    with pytest.raises(SystemExit, match="do not match"):
        check(find_versions(), tag)

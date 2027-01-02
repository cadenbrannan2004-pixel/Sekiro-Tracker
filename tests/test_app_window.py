import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from sekiro_tracker import app_settings, app_window, server

PLACE = {"x": 100, "y": 50, "width": 900, "height": 700}
LAPTOP = (0, 0, 1440, 900)
MONITOR = (1440, -200, 1920, 1080)


@pytest.fixture(autouse=True)
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "settings.json"
    monkeypatch.setattr(app_settings, "SETTINGS_PATH", path)
    monkeypatch.setattr(app_window, "screen_areas", lambda: [LAPTOP])
    return path


@pytest.mark.parametrize(
    ("moved", "areas", "found"),
    [
        ({}, [LAPTOP], True),
        ({"x": 1500, "y": -150}, [LAPTOP, MONITOR], True),
        ({"x": 1500, "y": -150}, [LAPTOP], False),
        ({"x": -7, "y": 0}, [LAPTOP], True),
        ({"x": -850}, [LAPTOP], False),
        ({"x": 1400}, [LAPTOP], False),
        ({"y": 890}, [LAPTOP], False),
        ({"y": -300}, [LAPTOP], False),
        ({}, [], False),
    ],
)
def test_a_place_counts_only_if_its_title_bar_can_be_reached(
    moved: dict, areas: list, found: bool
) -> None:
    assert app_window.on_a_screen({**PLACE, **moved}, areas) is found


@pytest.mark.parametrize(
    "saved",
    [
        None,
        "left",
        {},
        {**PLACE, "x": None},
        {**PLACE, "y": "50"},
        {**PLACE, "width": True},
        {**PLACE, "width": 100},
        {**PLACE, "height": 10},
        {**PLACE, "x": 5000},
    ],
)
def test_a_missing_damaged_or_lost_place_is_ignored(saved: object) -> None:
    assert app_window.saved_place({"window": saved}) is None


@pytest.mark.parametrize("windows", [True, False])
def test_only_windows_reopens_maximized(monkeypatch: pytest.MonkeyPatch, windows: bool) -> None:
    monkeypatch.setattr(app_window, "WINDOWS", windows)
    saved = {"window": {**PLACE, "maximized": True}}
    assert app_window.saved_place(saved) == {**PLACE, "maximized": windows}


def test_second_mac_screen_is_measured_from_the_top(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.undo()
    monkeypatch.setattr(app_window, "WINDOWS", False)
    screens = [
        SimpleNamespace(x=0, y=0, width=1440, height=900),
        SimpleNamespace(x=1440, y=20, width=1920, height=1080),
    ]
    monkeypatch.setattr(app_window, "webview", SimpleNamespace(screens=screens))
    assert app_window.screen_areas() == [LAPTOP, MONITOR]


def test_saving_the_place_keeps_every_other_setting(settings: Path) -> None:
    app_settings.update({"theme": "dark", "keepOnTop": "on"})
    app_settings.save_window(PLACE)
    app_settings.update({"refresh": "5"})
    assert json.loads(settings.read_text()) == {
        "theme": "dark",
        "keepOnTop": "on",
        "refresh": "5",
        "window": PLACE,
    }


def test_keep_on_top_applies_at_once_and_reset_turns_it_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    applied = Mock()
    monkeypatch.setattr(server, "keep_on_top", applied)
    client = server.app.test_client()
    for payload in ({"keepOnTop": "on"}, {"theme": "dark"}, {"keepOnTop": "maybe"}):
        assert client.post("/api/settings", json=payload).status_code == 200
    applied.assert_called_once_with(True)
    assert client.get("/api/settings").get_json()["settings"]["keepOnTop"] == "on"
    client.post("/api/settings/reset", json={})
    applied.assert_called_with(False)
    assert app_settings.load() == {}

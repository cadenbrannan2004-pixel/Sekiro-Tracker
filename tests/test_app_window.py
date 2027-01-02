import ctypes
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from sekiro_tracker import app_settings, app_window, server

PLACE = {"x": 100, "y": 50, "width": 900, "height": 700}
LAPTOP = (0, 0, 1440, 900)
MONITOR = (1440, -200, 1920, 1080)
DESKTOP = (0, 0, 1920, 1080)
LEFT = (-1920, 0, 1920, 1080)
ABOVE = (0, -1080, 1920, 1080)


@pytest.fixture(autouse=True)
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "settings.json"
    monkeypatch.setattr(app_settings, "SETTINGS_PATH", path)
    monkeypatch.setattr(app_window, "screen_areas", lambda: [LAPTOP])
    return path


@pytest.mark.parametrize(
    ("place", "areas", "kept"),
    [
        ((100, 50, 900, 700), [LAPTOP], True),
        ((100, 50, 900, 700), [], False),
        ((-32680, 50, 32766, 700), [DESKTOP], False),
        ((-1700, 50, 1800, 900), [DESKTOP], False),
        ((-1700, 50, 1800, 900), [LEFT, DESKTOP], True),
        ((100, 50, 900, 32766), [DESKTOP], False),
        ((100, 50, 32766, 700), [DESKTOP], False),
        ((990, 50, 900, 700), [LAPTOP, MONITOR], True),
        ((1500, -150, 900, 700), [LAPTOP, MONITOR], True),
        ((1500, -150, 900, 700), [LAPTOP], False),
        ((-1800, 100, 900, 700), [LEFT, DESKTOP], True),
        ((-1800, 100, 900, 700), [DESKTOP], False),
        ((100, -500, 900, 700), [DESKTOP, ABOVE], True),
        ((-7, 0, 900, 700), [LAPTOP], True),
        ((-100, 50, 900, 700), [LAPTOP], True),
        ((100, 450, 900, 700), [LAPTOP], True),
        ((-450, 50, 900, 700), [LAPTOP], True),
        ((-451, 50, 900, 700), [LAPTOP], False),
        ((100, 890, 900, 700), [LAPTOP], False),
        ((100, -100, 900, 700), [LAPTOP], False),
        ((10**400, 50, 900, 700), [LAPTOP], False),
        ((-(10**400), 50, 2 * 10**400, 700), [LAPTOP], False),
    ],
)
def test_a_place_is_kept_only_if_half_the_window_and_title_bar_show(
    monkeypatch: pytest.MonkeyPatch, place: tuple, areas: list, kept: bool
) -> None:
    monkeypatch.setattr(app_window, "screen_areas", lambda: areas)
    saved = dict(zip(("x", "y", "width", "height"), place, strict=True))
    expected = {**saved, "maximized": False} if kept else None
    assert app_window.saved_place({"window": saved}) == expected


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
    ],
)
def test_a_missing_or_damaged_place_is_ignored(saved: object) -> None:
    assert app_window.saved_place({"window": saved}) is None


@pytest.mark.parametrize("windows", [True, False])
def test_only_windows_reopens_maximized(monkeypatch: pytest.MonkeyPatch, windows: bool) -> None:
    monkeypatch.setattr(app_window, "WINDOWS", windows)
    saved = {"window": {**PLACE, "maximized": True}}
    assert app_window.saved_place(saved) == {**PLACE, "maximized": windows}


@pytest.mark.parametrize(
    ("native", "fails"),
    [
        (None, False),
        (SimpleNamespace(IsHandleCreated=False), False),
        (SimpleNamespace(IsHandleCreated=True), True),
    ],
)
def test_keep_on_top_only_fails_while_the_window_is_open(
    monkeypatch: pytest.MonkeyPatch, native: SimpleNamespace | None, fails: bool
) -> None:
    monkeypatch.setattr(app_window, "WINDOWS", True)
    winforms = SimpleNamespace(Func={"type": Mock()}, Type="type")
    monkeypatch.setitem(sys.modules, "webview.platforms.winforms", winforms)
    if native:
        native.Invoke = Mock(side_effect=RuntimeError("no window"))
    window = Mock(native=native)
    if fails:
        with pytest.raises(RuntimeError, match="no window"):
            app_window.keep_on_top(window, True)
    else:
        app_window.keep_on_top(window, True)


@pytest.mark.parametrize(
    ("area", "position"),
    [
        ((0, 0, 2560, 1392), (640, 266)),
        ((60, 0, 1860, 1080), (350, 110)),
        ((0, 48, 1920, 1032), (320, 134)),
        ((0, 0, 1280, 680), (0, 0)),
        ((0, 40, 1024, 728), (0, 40)),
        ((0, 0, 1706.7, 912), (213, 26)),
    ],
    ids=["large", "taskbar-left", "taskbar-top", "short", "small", "scaled"],
)
@pytest.mark.parametrize("window", [None, {**PLACE, "x": 90000}], ids=["first", "lost"])
def test_windows_opens_in_the_center_without_a_usable_place(
    monkeypatch: pytest.MonkeyPatch, window: dict | None, area: tuple, position: tuple
) -> None:
    create = MagicMock()
    monkeypatch.setattr(app_window, "WINDOWS", True)
    monkeypatch.setattr(app_window, "main_work_area", lambda: area)
    monkeypatch.setattr(app_window.webview, "create_window", create)
    monkeypatch.setattr(server, "keep_on_top", server.keep_on_top)
    if window:
        app_settings.save_window(window)
    app_window.open_window("")
    options = create.call_args.kwargs
    assert (options["x"], options["y"]) == position
    assert (options["width"], options["height"]) == (1280, 860)
    assert options["screen"] is None


@pytest.mark.parametrize("window", [None, PLACE], ids=["first", "saved"])
@pytest.mark.parametrize("broken", ["work area", "scale"])
def test_windows_opens_even_if_the_screen_cannot_be_measured(
    monkeypatch: pytest.MonkeyPatch, window: dict | None, broken: str
) -> None:
    monkeypatch.undo()
    monkeypatch.setattr(app_settings, "load", lambda: {"window": window})
    create = MagicMock()
    user32 = SimpleNamespace(SetProcessDPIAware=Mock(), SystemParametersInfoW=Mock(return_value=0))
    if broken == "work area":
        user32.GetDpiForSystem = lambda: 96
    monkeypatch.setattr(app_window, "WINDOWS", True)
    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(user32=user32), raising=False)
    monkeypatch.setattr(ctypes, "WinError", lambda: OSError("no work area"), raising=False)
    monkeypatch.setattr(app_window, "webview", SimpleNamespace(create_window=create, screens=[]))
    monkeypatch.setattr(server, "keep_on_top", server.keep_on_top)
    app_window.open_window("")
    options = create.call_args.kwargs
    assert "x" not in options and "y" not in options
    assert (options["width"], options["height"]) == (1280, 860)


def test_a_mac_centers_the_window_itself(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(app_window, "WINDOWS", False)
    assert app_window.normal_position() == {}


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

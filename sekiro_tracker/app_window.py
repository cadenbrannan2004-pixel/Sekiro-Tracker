import ctypes
import sys
from ctypes import wintypes

import webview

from . import app_settings, server

NORMAL = {"width": 1280, "height": 860}
MIN_SIZE = (480, 400)
TITLE_BAR = 40
GET_WORK_AREA = 48
MAC_FULL_SCREEN = 1 << 14
SCREEN_ERRORS = (OSError, AttributeError)

WINDOWS = sys.platform == "win32"


def open_window(url: str) -> webview.Window:
    settings = app_settings.load()
    place = saved_place(settings) or {**NORMAL, **normal_position(), "maximized": False}
    maximized = place.pop("maximized")
    window = webview.create_window(
        "Sekiro Tracker",
        url,
        min_size=MIN_SIZE,
        background_color="#0D1015" if settings.get("theme") == "dark" else "#F2EFE8",
        on_top=settings.get("keepOnTop") == "on",
        screen=webview.screens[0] if "x" in place and not WINDOWS else None,
        **place,
    )
    if maximized:
        window.events.shown += window.maximize
    window.events.closing += lambda: remember(window)
    server.keep_on_top = lambda on: keep_on_top(window, on)
    return window


def keep_on_top(window: webview.Window, on: bool) -> None:
    if not WINDOWS:
        window.on_top = on
        return
    from webview.platforms.winforms import Func, Type

    try:
        window.native.Invoke(Func[Type](lambda: setattr(window, "on_top", on)))
    except Exception:
        if getattr(window.native, "IsHandleCreated", False):
            raise


def remember(window: webview.Window) -> None:
    place = read_place(window)
    if place:
        app_settings.save_window(place)


def saved_place(settings: dict) -> dict | None:
    saved = settings.get("window")
    if not isinstance(saved, dict):
        return None
    place = {key: saved.get(key) for key in ("x", "y", "width", "height")}
    if any(type(value) is not int for value in place.values()):
        return None
    if place["width"] < MIN_SIZE[0] or place["height"] < MIN_SIZE[1]:
        return None
    try:
        screens = screen_areas()
    except SCREEN_ERRORS:
        return None
    if not all(half_visible(**{**place, "height": height}, screens=screens) for height in (place["height"], TITLE_BAR)):
        return None
    return {**place, "maximized": WINDOWS and saved.get("maximized") is True}


def normal_position() -> dict[str, int]:
    if not WINDOWS:
        return {}
    try:
        left, top, across, down = main_work_area()
    except SCREEN_ERRORS:
        return {}
    return {
        "x": round(left + max(0, across - NORMAL["width"]) / 2),
        "y": round(top + max(0, down - NORMAL["height"]) / 2),
    }


def main_work_area() -> tuple[float, float, float, float]:
    scale = windows_scale()
    area = wintypes.RECT()
    if not ctypes.windll.user32.SystemParametersInfoW(GET_WORK_AREA, 0, ctypes.byref(area), 0):
        raise ctypes.WinError()
    return area.left / scale, area.top / scale, (area.right - area.left) / scale, (area.bottom - area.top) / scale


def half_visible(x: int, y: int, width: int, height: int, screens: list[tuple[int, int, int, int]]) -> bool:
    visible = sum(
        max(0, min(x + width, left + across) - max(x, left)) * max(0, min(y + height, top + down) - max(y, top))
        for left, top, across, down in screens
    )
    return 2 * visible >= width * height


def screen_areas() -> list[tuple[int, int, int, int]]:
    if WINDOWS:
        scale = windows_scale()
        areas = [(s.x / scale, s.y / scale, s.width / scale, s.height / scale) for s in webview.screens]
    else:
        main = webview.screens[0]
        areas = [(s.x, main.height - s.y - s.height, s.width, s.height) for s in webview.screens]
    return [(round(x), round(y), round(width), round(height)) for x, y, width, height in areas]


def windows_scale() -> float:
    ctypes.windll.user32.SetProcessDPIAware()
    return ctypes.windll.user32.GetDpiForSystem() / 96


def read_place(window: webview.Window) -> dict | None:
    native = window.native
    if WINDOWS:
        from webview.platforms.winforms import WinForms

        states = WinForms.FormWindowState
        normal = native.WindowState == states.Normal
        bounds = native.Bounds if normal else native.RestoreBounds
        scale = windows_scale()
        place = {
            "x": bounds.X / scale,
            "y": bounds.Y / scale,
            "width": bounds.Width / scale,
            "height": bounds.Height / scale,
        }
        maximized = native.WindowState == states.Maximized
    else:
        if native.styleMask() & MAC_FULL_SCREEN:
            return None
        (x, bottom), (width, height) = native.frame()
        top = webview.screens[0].height - bottom - height
        place = {"x": x, "y": top, "width": width, "height": height}
        maximized = False
    return {**{key: round(value) for key, value in place.items()}, "maximized": maximized}

import pytest

import SekiroApp

FLAG = SekiroApp.SOUND_WITHOUT_CLICK


@pytest.mark.parametrize(
    ("settings", "before", "after"),
    [
        ({}, None, None),
        ({"pickupSound": "off"}, None, None),
        ({"pickupSound": "on"}, None, FLAG),
        ({"pickupSound": "off"}, FLAG, None),
        ({"pickupSound": "off"}, "--lang=de", "--lang=de"),
    ],
)
def test_sound_without_a_click_is_only_allowed_when_it_is_on(
    monkeypatch: pytest.MonkeyPatch, settings: dict, before: str | None, after: str | None
) -> None:
    monkeypatch.setenv(SekiroApp.BROWSER_OPTIONS, before or "")
    if before is None:
        monkeypatch.delenv(SekiroApp.BROWSER_OPTIONS)
    SekiroApp.allow_sound(settings)
    assert SekiroApp.os.environ.get(SekiroApp.BROWSER_OPTIONS) == after

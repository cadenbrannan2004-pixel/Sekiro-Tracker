import json
from pathlib import Path
from unittest.mock import Mock

import pytest
from flask.testing import FlaskClient

from sekiro_tracker import server


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FlaskClient:
    monkeypatch.setattr(server, "STATE_PATH", tmp_path / server.STATE_PATH.name)
    monkeypatch.setattr(server.app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(server.app_settings, "save_path", lambda: None)
    monkeypatch.setattr(server, "read_achievements", Mock(side_effect=RuntimeError("Steam access")))
    monkeypatch.setitem(server.app.config, "TESTING", True)
    return server.app.test_client()


@pytest.mark.parametrize("choice", ["closed", "open"])
def test_sidebar_choice_is_in_the_first_response(client: FlaskClient, choice: str) -> None:
    assert client.post("/api/settings", json={"sidebar": choice}).status_code == 200
    assert client.post("/api/settings", json={"sidebar": "half"}).status_code == 200
    assert client.get("/api/settings").get_json()["settings"]["sidebar"] == choice
    assert f' data-sidebar="{choice}"' in client.get("/").get_data(as_text=True)


def test_sidebar_starts_open_and_reset_restores_it(client: FlaskClient) -> None:
    assert client.post("/api/settings", json={"sidebar": "closed"}).status_code == 200
    assert client.post("/api/settings/reset", json={}).status_code == 200
    assert "data-sidebar=" not in client.get("/").get_data(as_text=True).split(">", 2)[1]


def html_tag(client: FlaskClient) -> str:
    return client.get("/").get_data(as_text=True).split(">", 2)[1]


def test_light_is_the_default_theme(client: FlaskClient) -> None:
    css = client.get("/style.css").get_data(as_text=True)
    assert "color-scheme: light" in css.split("}", 1)[0]
    assert "prefers-color-scheme" not in css
    assert "data-theme=" not in html_tag(client)


def test_text_size_is_in_the_first_response_and_other_sizes_are_ignored(
    client: FlaskClient,
) -> None:
    for size in ("130", "500"):
        assert client.post("/api/settings", json={"textSize": size}).status_code == 200
        assert ' data-text-size="130"' in html_tag(client)


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_saved_theme_is_in_the_first_response_until_reset(client: FlaskClient, theme: str) -> None:
    assert client.post("/api/settings", json={"theme": theme}).status_code == 200
    assert f' data-theme="{theme}"' in html_tag(client)
    assert client.post("/api/settings/reset", json={}).status_code == 200
    assert "data-theme=" not in html_tag(client)


@pytest.mark.parametrize("old", ["on", "off"])
def test_old_petals_setting_is_ignored(client: FlaskClient, old: str) -> None:
    kept = {"theme": "dark", "refresh": "5", "hiddenSections": ["beads"]}
    server.app_settings.SETTINGS_PATH.write_text(json.dumps({"petals": old, **kept}))
    assert client.get("/api/settings").get_json()["settings"] == kept
    assert "petals" not in html_tag(client)
    assert (
        client.post("/api/settings", json={"petals": "on", "sidebar": "closed"}).status_code == 200
    )
    assert client.get("/api/settings").get_json()["settings"] == {**kept, "sidebar": "closed"}


@pytest.mark.parametrize(
    ("sent", "kept"),
    [
        (["endings", "achievements", "run"], ["endings", "achievements", "run"]),
        (["beads", "settings", "beads", "nonsense", 7, None, {}, "run"], ["beads", "run"]),
        ([], []),
    ],
)
def test_page_order_keeps_known_names_once(
    client: FlaskClient, sent: list[object], kept: list[str]
) -> None:
    assert client.post("/api/settings", json={"pageOrder": sent}).status_code == 200
    assert client.get("/api/settings").get_json()["settings"]["pageOrder"] == kept
    assert f'data-page-order="{" ".join(kept)}"' in html_tag(client)
    server.app_settings.SETTINGS_PATH.write_text(json.dumps({"pageOrder": sent}))
    assert client.get("/api/settings").get_json()["settings"]["pageOrder"] == kept
    client.post("/api/settings/reset", json={})
    assert "data-page-order" not in html_tag(client)


def test_last_page_is_in_the_first_response_and_other_names_are_ignored(
    client: FlaskClient,
) -> None:
    for page in ("achievements", "settings"):
        assert (
            client.post("/api/settings", json={"openOn": "last", "lastPage": page}).status_code
            == 200
        )
        assert ' data-open-on="last" data-last-page="achievements"' in html_tag(client)


def test_every_section_has_a_switch_a_page_and_a_sidebar_entry(client: FlaskClient) -> None:
    page = client.get("/").get_data(as_text=True)
    for section in server.app_settings.SECTIONS:
        assert f'data-section-toggle="{section}"' in page
        assert f'data-page="{section}"' in page
        assert f'<li data-section="{section}"><a href="#/{section}">' in page


def test_the_status_is_announced_without_the_save_age(client: FlaskClient) -> None:
    page = client.get("/").get_data(as_text=True)
    assert '<span id="status" class="status" aria-live="polite">' in page
    assert '<span id="status-age" aria-live="off">' in page


def test_an_old_engine_is_sent_to_the_webview2_message_first(client: FlaskClient) -> None:
    head = client.get("/").get_data(as_text=True).split("<link", 1)[0]
    assert (
        '<script nomodule>window.onerror = function () { return true; }; location.replace("webview2.html");</script>'
        in head
    )
    message = client.get("/webview2.html").get_data(as_text=True)
    assert "WebView2 Runtime" in message
    assert "<script" not in message
    assert "<link" not in message

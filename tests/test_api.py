import json
from pathlib import Path
from unittest.mock import Mock

import pytest
from flask.testing import FlaskClient

from sekiro_tracker import server


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FlaskClient:
    for key in ("STATE_PATH", "SLOT_NAMES_PATH", "ENDING_STATE_PATH"):
        monkeypatch.setattr(server, key, tmp_path / getattr(server, key).name)
    monkeypatch.setattr(server.app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(server.app_settings, "save_path", lambda: None)
    monkeypatch.setattr(server, "read_achievements", Mock(side_effect=RuntimeError("Steam access")))
    monkeypatch.setitem(server.app.config, "TESTING", True)
    return server.app.test_client()


def test_slot_names(client: FlaskClient) -> None:
    assert client.get("/api/state").status_code == 404
    server.STATE_PATH.write_text('{"slots":{"0":{}}}')
    url = "/api/slot-names"
    assert client.post(url, json={"slot": "1", "name": "Wolf"}).status_code == 400
    assert client.post(url, json={"slot": "0", "name": " Wolf "}).status_code == 200
    assert client.get("/api/state").get_json()["names"] == {"0": "Wolf"}


def test_name_survives_missing_slot(client: FlaskClient, monkeypatch: pytest.MonkeyPatch) -> None:
    save_json = Mock(wraps=server.save_json)
    monkeypatch.setattr(server, "save_json", save_json)
    names = {"0": "Wolf"}
    server.SLOT_NAMES_PATH.write_text(json.dumps(names))
    server.STATE_PATH.write_text('{"slots":{}}')
    assert client.get("/api/state").status_code == 200
    saved = json.loads(server.SLOT_NAMES_PATH.read_text())
    server.STATE_PATH.write_text('{"slots":{"0":{}}}')
    restored = client.get("/api/state")
    assert restored.status_code == 200
    save_json.assert_not_called()
    assert saved == restored.get_json()["names"] == names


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


def test_every_section_has_a_switch_a_page_and_a_sidebar_entry(client: FlaskClient) -> None:
    page = client.get("/").get_data(as_text=True)
    for section in server.app_settings.SECTIONS:
        assert f'data-section-toggle="{section}"' in page
        assert f'data-page="{section}"' in page
        assert f'<li data-section="{section}"><a href="#/{section}">' in page

import json
from pathlib import Path
from unittest.mock import Mock

import pytest
from flask.testing import FlaskClient

from sekiro_tracker import server


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FlaskClient:
    for key in ("STATE_PATH", "SLOT_NAMES_PATH", "BOSS_STATE_PATH", "ENDING_STATE_PATH"):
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


class NameLost(AssertionError):
    """Only the known H01 failure should be expected."""


@pytest.mark.xfail(strict=True, raises=NameLost, reason="H01: GET prunes temporarily absent slots")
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
    if saved == {} and restored.get_json()["names"] == {}:
        raise NameLost("The empty snapshot erased slot 0's name")
    save_json.assert_not_called()
    assert saved == restored.get_json()["names"] == names

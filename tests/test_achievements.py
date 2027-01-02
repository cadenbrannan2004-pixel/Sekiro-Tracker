import json
import struct
from pathlib import Path

import pytest

from sekiro_tracker import server, steam_achievements
from sekiro_tracker.achievement_catalog import ACHIEVEMENTS, PIECES, get_achievement_list
from sekiro_tracker.boss_map import (
    HIDDEN_BOSSES,
    MAN_WITHOUT_EQUAL,
    REQUIRED_BOSSES,
    get_account_bosses,
)

ACCOUNT = 1


def kv(value: dict) -> bytes:
    out = b""
    for key, item in value.items():
        name = key.encode() + b"\0"
        if isinstance(item, dict):
            out += b"\x00" + name + kv(item)
        elif isinstance(item, int):
            out += b"\x02" + name + struct.pack("<i", item)
        else:
            out += b"\x01" + name + item.encode() + b"\0"
    return out + b"\x08"


@pytest.fixture
def stats_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(steam_achievements, "steam_path", lambda: tmp_path)
    path = tmp_path / "appcache" / "stats"
    path.mkdir(parents=True)
    return path


def write_steam(stats_dir: Path, names: list[str], unlocked: int) -> None:
    app = steam_achievements.APP_ID
    bits = {str(i): {"display": {"name": {"english": n}}} for i, n in enumerate(names)}
    schema = {str(app): {"stats": {"1": {"bits": bits}}}}
    (stats_dir / f"UserGameStatsSchema_{app}.bin").write_bytes(kv(schema))
    user = {"cache": {"1": {"data": unlocked}}}
    (stats_dir / f"UserGameStats_{ACCOUNT}_{app}.bin").write_bytes(kv(user))


def read() -> dict[str, bool | None] | None:
    return steam_achievements.read_achievements(steam_achievements.STEAM_ID64_BASE + ACCOUNT)


def test_catalog_covers_bosses_and_pieces() -> None:
    names = {boss.achievement for boss in REQUIRED_BOSSES + HIDDEN_BOSSES if boss.achievement}
    assert names | {MAN_WITHOUT_EQUAL} | set(PIECES) <= set(ACHIEVEMENTS)
    assert len(ACHIEVEMENTS) == 34
    assert all(ACHIEVEMENTS.values())


def test_missing_steam_files_list_everything_as_unknown(stats_dir: Path) -> None:
    rows = get_achievement_list(read())
    assert [row["name"] for row in rows] == list(ACHIEVEMENTS)
    assert all(row["complete"] is None for row in rows)


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"\0" * 5000,
        kv({"other": 1}),
        kv({"cache": "bad"}),
        kv({"cache": {"1": {"data": "bad"}}}),
    ],
    ids=["empty", "zero-filled", "missing-cache", "bad-cache", "bad-data"],
)
def test_damaged_steam_file_is_unknown(stats_dir: Path, content: bytes) -> None:
    write_steam(stats_dir, ["Sekiro"], 1)
    next(stats_dir.glob("UserGameStats_*")).write_bytes(content)
    assert read() is None


def test_mixed_missing_and_extra_names(stats_dir: Path) -> None:
    write_steam(stats_dir, ["Sekiro", "Shura", "New Achievement"], 0b010)
    rows = get_achievement_list(read())
    status = {row["name"]: row["complete"] for row in rows}
    assert len(rows) == len(ACHIEVEMENTS) + 1
    assert status["Sekiro"] is False
    assert status["Shura"] is True
    assert status["New Achievement"] is False
    assert status["Purification"] is None
    assert rows[-1]["name"] == "Shura"


@pytest.mark.parametrize("second", [{}, {"2": {"other": 1}}], ids=["no-stat", "no-data"])
def test_missing_stat_is_unknown_only_for_its_achievements(stats_dir: Path, second: dict) -> None:
    write_steam(stats_dir, [], 0)
    app = str(steam_achievements.APP_ID)
    stats = {
        stat: {"bits": {str(i): {"display": {"name": {"english": n}}} for i, n in enumerate(names)}}
        for stat, names in {
            "1": ["Shura", "Genichiro Ashina"],
            "2": ["Guardian Ape", MAN_WITHOUT_EQUAL, "New Achievement"],
        }.items()
    }
    (stats_dir / f"UserGameStatsSchema_{app}.bin").write_bytes(kv({app: {"stats": stats}}))
    user = {"cache": {"1": {"data": 0b10}, **second}}
    (stats_dir / f"UserGameStats_{ACCOUNT}_{app}.bin").write_bytes(kv(user))

    unlocked = read()
    status = {row["name"]: row["complete"] for row in get_achievement_list(unlocked)}
    assert status["Shura"] is False
    assert status["Genichiro Ashina"] is True
    assert status["Guardian Ape"] is None
    assert "New Achievement" in status
    assert status["New Achievement"] is None

    account = get_account_bosses(unlocked, [])
    defeated = {boss["id"]: boss["defeated"] for boss in account["required"]}
    assert defeated["genichiro"] is True
    assert defeated["guardian_ape"] is None
    assert account["man_without_equal"] is None


def test_explicit_zero_is_not_yet(stats_dir: Path) -> None:
    write_steam(stats_dir, ["Sekiro", "Shura"], 0)
    assert read() == {"Sekiro": False, "Shura": False}


@pytest.mark.parametrize("state", [None, {"slots": {}}, {"slots": {"0": {}}}])
def test_api_always_returns_the_full_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, state: dict | None
) -> None:
    monkeypatch.setattr(server, "STATE_PATH", tmp_path / "state.json")
    monkeypatch.setattr(server.app_settings, "save_path", lambda: None)
    if state is not None:
        server.STATE_PATH.write_text(json.dumps(state))
    response = server.app.test_client().get("/api/state")
    assert response.status_code == 200
    body = response.get_json()
    assert (body["save_problem"], body["slots"]) == ("missing", {})
    assert [row["name"] for row in body["achievements"]] == list(ACHIEVEMENTS)
    assert all(row["defeated"] is None for row in body["bosses"]["required"])

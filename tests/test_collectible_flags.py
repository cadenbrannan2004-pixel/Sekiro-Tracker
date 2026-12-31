import json
from pathlib import Path

import pytest
from save_layout import SLOT_SIZE, blank_slot

from sekiro_tracker import server, tracker
from sekiro_tracker.achievements import build_report
from sekiro_tracker.bead_map import PRAYER_BEADS
from sekiro_tracker.event_flags import BLOCK_OFFSETS
from sekiro_tracker.gourd_map import GOURD_SEEDS

BEAD, SEED = 6760, 6723
KAWARADA = "General Naomori Kawarada"
SKILL_FLAGS = {"Chained Ogre": 6710, "Blazing Bull": 6711, "Armored Warrior": 6715}
BEAD_FLAGS = {"Chained Ogre": 6761, "Blazing Bull": 6765, "Armored Warrior": 6771}


def slot_with(*flags: int) -> bytearray:
    data = blank_slot()
    for flag in flags:
        block, number = divmod(flag, 1000)
        data[BLOCK_OFFSETS[block] + number // 32 * 4 + 3 - number % 32 // 8] |= 0x80 >> number % 8
    return data


def collected(kind: str, *flags: int) -> list[str]:
    return [row["name"] for row in build_report(bytes(slot_with(*flags)))[kind] if row["collected"]]


def test_every_bead_and_seed_has_its_own_flag() -> None:
    beads = [row.event_flag_id for row in PRAYER_BEADS]
    seeds = [row.event_flag_id for row in GOURD_SEEDS]
    assert sorted(filter(None, beads)) == list(range(6760, 6800))
    assert sorted(filter(None, seeds)) == list(range(6721, 6730))
    assert (len(beads), len(seeds)) == (40, 9)


@pytest.mark.parametrize(
    ("flags", "bead", "seed"),
    [
        pytest.param((BEAD, SEED), True, True, id="beat him"),
        pytest.param((SEED, 71102250), False, True, id="bought only the seed"),
        pytest.param((BEAD, 71102270), True, False, id="bought only the bead"),
        pytest.param((BEAD, SEED, 71102250, 71102270), True, True, id="bought both"),
        pytest.param((), False, False, id="neither"),
    ],
)
def test_kawaradas_rewards_are_read_apart(flags: tuple[int, ...], bead: bool, seed: bool) -> None:
    assert collected("prayer_beads", *flags) == [KAWARADA] * bead
    assert collected("gourd_seeds", *flags) == [KAWARADA] * seed


@pytest.mark.parametrize("name", BEAD_FLAGS)
def test_a_bosss_skill_is_not_its_bead(name: str) -> None:
    assert collected("prayer_beads", BEAD_FLAGS[name], SKILL_FLAGS[name]) == [name]
    assert collected("prayer_beads", BEAD_FLAGS[name]) == [name]
    assert collected("prayer_beads", SKILL_FLAGS[name]) == []


@pytest.mark.parametrize("old", [{}, {"format": tracker.SNAPSHOT_FORMAT - 1}])
def test_progress_from_an_older_build_waits_for_the_first_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, old: dict
) -> None:
    save = tmp_path / "76561197960265729" / "S0000.sl2"
    save.parent.mkdir()
    data = bytearray(0xA00484 + 10)
    data[0] = data[0xA00484] = 1
    data[0x310 : 0x310 + SLOT_SIZE] = slot_with(BEAD)
    save.write_bytes(data)
    state = tmp_path / "achievement_state.json"
    monkeypatch.setattr(tracker, "OUTPUT_PATH", state)
    monkeypatch.setattr(server, "STATE_PATH", state)
    monkeypatch.setattr(server.app_settings, "SETTINGS_PATH", tmp_path / "settings.json")
    monkeypatch.setattr(server.app_settings, "save_path", lambda: save)
    client = server.app.test_client()

    tracker.update_snapshot(save, None)
    snapshot = json.loads(state.read_text())
    snapshot.pop("format")
    for row in snapshot["slots"]["0"]["report"]["prayer_beads"]:
        row["collected"] = False
    state.write_text(json.dumps(snapshot | old))
    first = client.get("/api/state").get_json()
    assert (first["slots"], first["waiting"]) == ({}, True)

    tracker.update_snapshot(save, None)
    shown = client.get("/api/state").get_json()
    assert "format" not in shown
    beads = shown["slots"]["0"]["report"]["prayer_beads"]
    assert [row["name"] for row in beads if row["collected"]] == [KAWARADA]

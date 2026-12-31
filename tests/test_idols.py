import json
from pathlib import Path

import pytest

from sekiro_tracker import idol_map, tracker
from sekiro_tracker.achievements import build_report
from sekiro_tracker.event_flags import read_flag
from sekiro_tracker.idol_map import AREAS

SLOT_SIZE = 0x100000
GROUP_STARTS = {
    11000: 0xA34,
    11100: 0xF34,
    11110: 0x1434,
    11120: 0x1934,
    11300: 0x2834,
    11500: 0x2D34,
    11700: 0x3734,
    12000: 0x4134,
    12500: 0x4634,
}
BOSSES_START = 0x4B4
OWL, DRAGON, EMMA = 9308, 9310, 9315
IDOLS = [idol for area in AREAS for idol in area.idols]


def slot(*flags: int) -> bytes:
    data = bytearray(SLOT_SIZE)
    for flag in flags:
        start = BOSSES_START if flag // 1000 == 9 else GROUP_STARTS[flag // 1000]
        bit = flag % 1000
        word = start + bit // 32 * 4
        value = int.from_bytes(data[word : word + 4], "little") | 1 << (31 - bit % 32)
        data[word : word + 4] = value.to_bytes(4, "little")
    return bytes(data)


def areas(*flags: int) -> dict[str, dict]:
    return {area["id"]: area for area in build_report(slot(*flags))["areas"]}


def idols(area: dict) -> dict[str, str]:
    return {idol["name"]: idol["status"] for idol in area["idols"]}


def flags_in(area_id: str) -> list[int]:
    return [idol.flag for area in AREAS if area.id == area_id for idol in area.idols]


def test_every_idol_is_listed_once() -> None:
    assert len(IDOLS) == 55
    assert len({idol.flag for idol in IDOLS}) == len({idol.name for idol in IDOLS}) == 55
    assert {idol.flag // 1000 for idol in IDOLS} == set(GROUP_STARTS)
    assert [len(area.idols) for area in AREAS] == [8, 6, 10, 2, 7, 6, 7, 9]


@pytest.mark.parametrize("idol", IDOLS, ids=lambda idol: idol.name)
def test_each_flag_marks_only_its_idol(idol) -> None:
    data = slot(idol.flag)
    assert [other for other in IDOLS if read_flag(data, other.flag)] == [idol]


@pytest.mark.parametrize("area", AREAS, ids=lambda area: area.id)
def test_each_area_counts_its_idols(area) -> None:
    owl = [OWL] if area.id == "fountainhead" else []
    one = areas(area.idols[0].flag, *owl)
    assert [id for id, row in one.items() if row["status"] == "found"] == [area.id]
    assert one[area.id]["found"] == 1
    first = area.idols[0]
    row = {"id": first.flag, "name": first.name, "status": "found", "after": ""}
    assert one[area.id]["idols"][-1] == row
    every = areas(*flags_in(area.id), *owl)[area.id]
    assert every["found"] == len(area.idols)
    assert set(idols(every).values()) == {"found"}


def test_new_run_has_no_idols() -> None:
    rows = areas()
    assert {row["status"] for id, row in rows.items() if id != "fountainhead"} == {"not_found"}
    assert rows["fountainhead"]["status"] == "choice"
    assert all(row["found"] == 0 for row in rows.values())


def test_shura_closes_the_loyal_idols() -> None:
    rows = areas(EMMA, *flags_in("castle")[:3])
    assert rows["fountainhead"]["status"] == "closed"
    assert set(idols(rows["fountainhead"]).values()) == {"closed"}
    assert idols(rows["castle"])["Near Secret Passage"] == "closed"
    assert idols(rows["castle"])["Old Grave"] == "not_found"
    assert idols(rows["outskirts"])["Flames of Hatred"] == "closed"
    assert idols(rows["hirata"])["Hirata Estate - Hidden Temple"] == "not_found"


def test_loyal_idols_open_with_their_boss() -> None:
    rows = areas(OWL)
    assert rows["fountainhead"]["status"] == "not_found"
    late = {row["name"]: row for area in rows.values() for row in area["idols"]}
    assert late["Flames of Hatred"]["status"] == "later"
    assert late["Flames of Hatred"]["after"] == "Divine Dragon"
    assert late["Hirata Estate - Hidden Temple"]["status"] == "not_found"
    assert late["Near Secret Passage"]["after"] == "Divine Dragon"
    rows = areas(OWL, DRAGON)
    assert idols(rows["outskirts"])["Flames of Hatred"] == "not_found"
    assert idols(rows["castle"])["Near Secret Passage"] == "not_found"


@pytest.mark.parametrize("bosses", [[], [EMMA], [OWL, EMMA]])
def test_contradictory_route_makes_no_claim(bosses: list[int]) -> None:
    area = areas(12500000, *bosses)["fountainhead"]
    assert area["status"] == "found"
    assert sorted(set(idols(area).values())) == ["found", "unknown"]


def test_contradictory_bosses_leave_the_loyal_area_unknown() -> None:
    assert areas(OWL, EMMA)["fountainhead"]["status"] == "unknown"
    assert areas(OWL, EMMA)["senpou"]["status"] == "not_found"


@pytest.mark.parametrize("length", [0, 0xA34, 0x4634 + 3])
def test_short_data_is_unknown(length: int) -> None:
    data = slot(*(idol.flag for idol in IDOLS))[:length]
    for idol in IDOLS:
        start = GROUP_STARTS[idol.flag // 1000]
        assert read_flag(data, idol.flag) is (True if start + 4 <= length else None)


def test_unreadable_area_is_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        idol_map,
        "read_flag",
        lambda data, flag: None if flag >= 12000000 else read_flag(data, flag),
    )
    rows = areas(OWL, 11100000, 12000000)
    assert rows["senpou"]["status"] == rows["fountainhead"]["status"] == "unknown"
    assert rows["senpou"]["found"] == 0
    assert rows["outskirts"]["status"] == "found"


def test_idol_flags_do_not_touch_other_results() -> None:
    for fill in (0, 255):
        data = bytearray([fill]) * SLOT_SIZE
        before = build_report(bytes(data))
        for start in GROUP_STARTS.values():
            data[start : start + 0x80] = bytes([255 - fill]) * 0x80
        after = build_report(bytes(data))
        assert before.pop("areas") != after.pop("areas")
        for report in (before, after):
            for name in ("Lapis Lazuli", "Treasure Carp Scale"):
                report["quantity_targets"][name].pop("run")
                report["quantity_targets"][name].pop("collected")
        assert before == after


def test_characters_and_new_game_plus_are_separate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = bytearray(0xA00484 + 10)
    data[0] = data[0xA00484] = data[0xA00485] = 1
    data[0x310 : 0x310 + SLOT_SIZE] = slot(OWL, *(idol.flag for idol in IDOLS))
    fresh = bytearray(slot(11100000))
    fresh[0x33F34] = 4
    start = 0x310 + 0x100010
    data[start : start + SLOT_SIZE] = fresh
    save = tmp_path / "S0000.sl2"
    save.write_bytes(data)
    monkeypatch.setattr(tracker, "OUTPUT_PATH", tmp_path / "state.json")
    tracker.update_snapshot(save, None)
    slots = json.loads(tracker.OUTPUT_PATH.read_text())["slots"]
    found = {id: sum(a["found"] for a in row["report"]["areas"]) for id, row in slots.items()}
    assert found == {"0": 55, "1": 1}

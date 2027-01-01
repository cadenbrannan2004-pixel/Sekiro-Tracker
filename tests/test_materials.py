import json
import struct
from pathlib import Path

import pytest
from save_layout import blank_slot

from sekiro_tracker import material_map, tracker
from sekiro_tracker.achievements import build_report
from sekiro_tracker.event_flags import read_flag
from sekiro_tracker.inventory_reader import INVENTORY_START, ITEM_TYPE_GOOD
from sekiro_tracker.playthrough import get_playthrough
from sekiro_tracker.stats_reader import NG_PLUS_OFFSET

SLOT_SIZE = 0x100000
BLOCK_STARTS = {
    9: 0x4B4,
    11000: 0xA34,
    11110: 0x1434,
    11500: 0x2D34,
    11700: 0x3734,
    12000: 0x4134,
    12500: 0x4634,
    50002: 0x15034,
    50006: 0x15234,
    51000: 0x15434,
    51110: 0x15E34,
    51500: 0x17734,
    51700: 0x18134,
    52500: 0x19034,
    71501: 0x2C1B4,
    72501: 0x2DAB4,
}
SCALE_FLAGS = {
    **dict.fromkeys([51000280, 51110460, 51700920, 51500230, 50006250], 1),
    **dict.fromkeys([11000450, 11000451, 11000452, 11000453, 11000459, 11000460], 1),
    **dict.fromkeys([11110652, 12000690, 12000691, 11700450, 11700451, 11500562], 1),
    **dict.fromkeys([12500610, 12500611, 12500612, 12500621, 12500622, 12500623, 12500627], 1),
    **dict.fromkeys([52500100, 52500120, 52500570, 52500440, 52500450, 52500460], 1),
    **dict.fromkeys([52500480, 52500490, 71501070], 1),
    71501071: 2,
    50006251: 3,
    50006281: 5,
}
LAPIS_FLAGS = {52500930: 1, 50002040: 2, 72501020: 1, 72501021: 2, 50006361: 1, 50006366: 1}
ALL_SCALES = [flag for flag in SCALE_FLAGS if flag != 71501070]
ALL_LAPIS = [52500930, 50002040, 72501021, 50006361]
OWL, DRAGON, EMMA = 9308, 9310, 9315
SCALE, LAPIS = "Treasure Carp Scale", "Lapis Lazuli"
REWARD = "Use a Pot Noble's Truly Precious Bait, then check where his pot was"
MOB = "Buy from the Exiled Memorial Mob, 500 sen each"


def slot(*flags: int, ng: int = 0, scales: int = 0) -> bytes:
    data = blank_slot()
    for flag in flags:
        bit = flag % 1000
        word = BLOCK_STARTS[flag // 1000] + bit // 32 * 4
        value = int.from_bytes(data[word : word + 4], "little") | 1 << (31 - bit % 32)
        data[word : word + 4] = value.to_bytes(4, "little")
    if scales:
        struct.pack_into("<IIII", data, INVENTORY_START, ITEM_TYPE_GOOD, 10000, scales, 0)
    data[NG_PLUS_OFFSET] = ng
    return bytes(data)


def run(material: str, *flags: int, ng: int = 0) -> dict:
    return build_report(slot(*flags, ng=ng))["quantity_targets"][material]["run"]


def places(material: str, *flags: int, ng: int = 0) -> dict[str, dict]:
    areas = run(material, *flags, ng=ng)["areas"]
    return {place["name"]: place for area in areas for place in area["places"]}


def test_totals_and_names() -> None:
    assert (run(SCALE)["found"], run(SCALE)["total"]) == (0, 42)
    assert (run(LAPIS)["found"], run(LAPIS)["total"]) == (0, 6)
    totals = [sum(p["total"] for p in area["places"]) for area in run(SCALE)["areas"]]
    assert totals == [7, 2, 2, 3, 9, 19]
    names = [p.name for m in material_map.MATERIALS.values() for a in m.values() for p in a]
    assert len(set(names)) == len(names)


@pytest.mark.parametrize(("flag", "amount"), (SCALE_FLAGS | LAPIS_FLAGS).items())
def test_each_flag_adds_its_amount_to_one_place(flag: int, amount: int) -> None:
    material, other = (SCALE, LAPIS) if flag in SCALE_FLAGS else (LAPIS, SCALE)
    assert run(material, OWL, DRAGON, flag)["found"] == amount
    assert run(other, OWL, DRAGON, flag)["found"] == 0
    rows = places(material, OWL, DRAGON, flag).values()
    assert [place["found"] for place in rows if place["found"]] == [amount]


def test_everything_found() -> None:
    assert run(SCALE, OWL, DRAGON, *ALL_SCALES)["found"] == 42
    assert run(LAPIS, OWL, DRAGON, *ALL_LAPIS)["found"] == 6
    rows = places(SCALE, OWL, DRAGON, *ALL_SCALES).values()
    assert {place["status"] for place in rows} == {"found"}


def test_randomizer_carp_flags_are_ignored() -> None:
    assert run(SCALE, *range(52500960, 52500979))["found"] == 0


@pytest.mark.parametrize("flags", [[50006361], [50006366], [50006361, 50006366]])
def test_a_run_has_one_noble_reward(flags: list[int]) -> None:
    assert run(LAPIS, OWL, *flags)["found"] == 1
    assert places(LAPIS, OWL, *flags)[REWARD]["status"] == "found"


def test_shop_count_is_partial_until_sold_out() -> None:
    assert places(SCALE, 71501070)[MOB] == {
        "id": "71501070",
        "name": MOB,
        "hint": "",
        "dive": False,
        "found": 1,
        "total": 2,
        "status": "not_found",
        "after": "",
    }
    assert places(SCALE, 71501071)[MOB]["status"] == "found"
    assert places(SCALE, 71501070, 71501071)[MOB]["found"] == 2


def test_missing_places_come_first() -> None:
    hirata = run(SCALE, 51000280, 11000450)["areas"][0]["places"]
    assert [place["status"] == "found" for place in hirata] == [False] * 4 + [True] * 2


def test_spending_changes_only_the_held_amount() -> None:
    rich = build_report(slot(51000280, scales=1))["quantity_targets"][SCALE]
    spent = build_report(slot(51000280))["quantity_targets"][SCALE]
    assert (rich.pop("have"), spent.pop("have")) == (1, 0)
    assert rich == spent
    assert rich["run"]["found"] == 1
    assert "complete" not in rich


def test_story_choice_follows_the_boss_view() -> None:
    palace = "Hidden room below Mibu Manor"
    demon = "Defeat the Demon of Hatred"
    priest = "Give the Head Priest Water of the Palace, reload, then kill him"
    before, loyal, shura = [], [OWL], [EMMA]
    for route, status in ((before, "choice"), (loyal, "not_found"), (shura, "closed")):
        assert places(SCALE, *route)[palace]["status"] == status
        assert places(SCALE, *route)[priest]["status"] == status
        assert places(SCALE, *route)["Carp near the first bridge"]["status"] == "not_found"
    assert places(LAPIS, OWL)[demon]["status"] == "later"
    assert places(LAPIS, OWL)[demon]["after"] == "Divine Dragon"
    assert places(LAPIS, OWL, DRAGON)[demon]["status"] == "not_found"
    assert {place["status"] for place in places(LAPIS, EMMA).values()} == {"closed"}
    closed = [p for p in places(SCALE, EMMA).values() if p["status"] == "closed"]
    assert sum(place["total"] for place in closed) == 24


@pytest.mark.parametrize("bosses", [[], [EMMA], [OWL, EMMA]])
def test_contradictory_route_makes_no_claim(bosses: list[int]) -> None:
    rows = places(SCALE, 52500440, *bosses)
    assert rows["Lake carp under the Feeding Grounds"]["status"] == "unknown"
    assert rows["Carp in the temple pond"]["status"] == "not_found"
    assert run(SCALE, 52500440, *bosses)["found"] == 1


def test_old_purchase_does_not_look_like_a_contradiction() -> None:
    rows = places(LAPIS, 72501021, ng=1)
    assert (
        rows["Defeat the Shichimen Warrior under the waterfall behind the Flower Viewing Stage"][
            "status"
        ]
        == "choice"
    )


def test_notes_say_when_the_total_could_be_wrong() -> None:
    always = [material_map.CARP_NOTE, material_map.DIVE_NOTE, material_map.ATTENDANT_NOTE]
    assert run(SCALE)["notes"] == always
    assert run(SCALE, 71501071)["notes"] == always
    assert material_map.SHOP_NOTE in run(SCALE, 71501071, ng=1)["notes"]
    assert material_map.SHOP_NOTE not in run(SCALE, ng=1)["notes"]
    assert run(LAPIS)["notes"] == [material_map.REWARD_NOTE]
    assert run(SCALE, EMMA)["notes"] == always[:2]
    assert run(SCALE, OWL, DRAGON, *ALL_SCALES)["notes"] == always[:1]
    assert run(LAPIS, 50006361)["notes"] == run(LAPIS, EMMA)["notes"] == []


@pytest.mark.parametrize("length", [0, 0x4B4 + 0x80, 0x15434, 0x2C1B4])
def test_short_data_is_unknown(length: int) -> None:
    data = slot(*SCALE_FLAGS, *LAPIS_FLAGS)[:length]
    for row in material_map.get_material_runs(data, get_playthrough(data)).values():
        assert row["found"] is None


def test_unreadable_place_makes_the_total_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        material_map,
        "read_flag",
        lambda data, flag: None if flag == 51000280 else read_flag(data, flag),
    )
    assert run(SCALE, 11000450)["found"] is None
    rows = places(SCALE, 11000450)
    assert rows["On the shore near the first bridge"]["status"] == "unknown"
    assert rows["Carp near the first bridge"]["status"] == "found"
    assert run(LAPIS)["found"] == 0


def test_material_flags_do_not_touch_other_results() -> None:
    before, after = build_report(slot()), build_report(slot(*SCALE_FLAGS, *LAPIS_FLAGS))
    assert before.pop("quantity_targets") != after.pop("quantity_targets")
    assert before == after


def test_characters_and_new_game_plus_are_separate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = bytearray(0xA00484 + 10)
    data[0] = data[0xA00484] = data[0xA00485] = 1
    characters = [slot(OWL, *ALL_SCALES), slot(51000280, ng=1, scales=30)]
    for index, character in enumerate(characters):
        start = 0x310 + index * 0x100010
        data[start : start + SLOT_SIZE] = character
    save = tmp_path / "S0000.sl2"
    save.write_bytes(data)
    monkeypatch.setattr(tracker, "OUTPUT_PATH", tmp_path / "state.json")
    tracker.update_snapshot(save, None)
    slots = json.loads(tracker.OUTPUT_PATH.read_text())["slots"]
    rows = {id: row["report"]["quantity_targets"][SCALE] for id, row in slots.items()}
    assert {id: (row["have"], row["run"]["found"]) for id, row in rows.items()} == {
        "0": (0, 42),
        "1": (30, 1),
    }


def test_new_game_plus_marks_no_place_but_keeps_what_is_held_and_spent() -> None:
    row = build_report(slot(ng=2, scales=21))["quantity_targets"][SCALE]
    assert (row["have"], row["run"]["found"]) == (21, 0)
    assert row["collected"] == {"amount": 21, "at_least": True, "readable": True}
    assert {p["found"] for area in row["run"]["areas"] for p in area["places"]} == {0}


def test_first_run_places_add_up_to_the_count() -> None:
    row = run(SCALE, 51000280, 11000459, 71501070, 12000690)
    assert row["found"] == 4
    assert [sum(p["found"] for p in area["places"]) for area in row["areas"]] == [2, 0, 1, 0, 1, 0]


def test_diving_is_a_tag_and_directions_are_kept() -> None:
    rows = places(SCALE)
    assert sum(row["dive"] for row in rows.values()) == 10
    assert not any("diving" in name for name in rows)
    assert rows["Hidden room below Mibu Manor"]["hint"]
    assert rows["Give the Head Priest Water of the Palace, reload, then kill him"]["hint"]


def test_the_guide_lists_the_same_places_without_a_status() -> None:
    guide = material_map.get_material_places()
    for material in (SCALE, LAPIS):
        names = [p["name"] for area in guide[material] for p in area["places"]]
        assert sorted(names) == sorted(places(material))
        assert (
            sum(p["total"] for a in guide[material] for p in a["places"]) == run(material)["total"]
        )
    assert all(
        place.keys() == {"name", "hint", "dive", "total"}
        for areas in guide.values()
        for area in areas
        for place in area["places"]
    )

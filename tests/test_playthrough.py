import json
import re
import struct
from pathlib import Path

import pytest
from save_layout import blank_slot

from sekiro_tracker import playthrough, server, tracker
from sekiro_tracker.achievements import build_report
from sekiro_tracker.boss_map import REQUIRED_BOSSES, get_account_bosses, get_boss_kills
from sekiro_tracker.event_flags import read_flag
from sekiro_tracker.inventory_reader import INVENTORY_START, ITEM_TYPE_GOOD
from sekiro_tracker.playthrough import get_playthrough
from sekiro_tracker.stats_reader import NG_PLUS_OFFSET

SLOT_SIZE = 0x100000
FLAGS = {
    "gyoubu": 9301,
    "lady_butterfly": 9302,
    "genichiro": 9303,
    "guardian_ape": 9304,
    "folding_screen_monkeys": 9305,
    "corrupted_monk_ghost": 9306,
    "headless_ape": 9307,
    "great_shinobi_owl": 9308,
    "true_corrupted_monk": 9309,
    "divine_dragon": 9310,
    "isshin_sword_saint": 9312,
    "demon_of_hatred": 9313,
    "emma": 9315,
    "isshin_ashina": 9316,
    "owl_father": 9317,
}
MIDDLE = ["folding_screen_monkeys", "guardian_ape", "corrupted_monk_ghost"]
BEFORE_CHOICE = ["gyoubu", "genichiro", *MIDDLE]
LOYAL = ["great_shinobi_owl", "true_corrupted_monk", "divine_dragon", "isshin_sword_saint"]
LOYAL_ONLY = {*LOYAL, "owl_father", "demon_of_hatred"}
SHURA = ["emma", "isshin_ashina"]


def slot(*beaten: str, items: tuple[int, ...] = (), ng: int = 0) -> bytes:
    data = blank_slot()
    for boss in beaten:
        bit = FLAGS[boss] - 9000
        word = 0x4B4 + bit // 32 * 4
        value = int.from_bytes(data[word : word + 4], "little") | 1 << (31 - bit % 32)
        data[word : word + 4] = value.to_bytes(4, "little")
    for i, item in enumerate(items):
        record = (ITEM_TYPE_GOOD | i, item, 1, i)
        struct.pack_into("<IIII", data, INVENTORY_START + i * 16, *record)
    data[NG_PLUS_OFFSET] = ng
    return bytes(data)


def statuses(*beaten: str) -> dict[str, str]:
    return {row["id"]: row["status"] for row in get_playthrough(slot(*beaten))["bosses"]}


def having(status: str, *beaten: str) -> set[str]:
    return {id for id, value in statuses(*beaten).items() if value == status}


def account(*slots: bytes) -> dict[str, bool | None]:
    rows = get_account_bosses(None, [get_boss_kills(data) for data in slots])["required"]
    return {row["id"]: row["defeated"] for row in rows if not row["achievement"]}


@pytest.mark.parametrize("boss", FLAGS)
def test_each_flag_marks_only_its_boss(boss: str) -> None:
    data = slot(boss)
    assert {b.id for b in REQUIRED_BOSSES if read_flag(data, b.flag)} == {boss}
    assert {b.id: b.flag for b in REQUIRED_BOSSES} == FLAGS
    assert having("beaten", boss) == {boss}


def test_boss_flags_do_not_touch_beads_or_seeds() -> None:
    for data in (bytes(SLOT_SIZE), bytes([255]) * SLOT_SIZE):
        changed = bytearray(data)
        changed[0x4B4:0x534] = bytes(255 - byte for byte in data[0x4B4:0x534])
        before, after = build_report(data), build_report(bytes(changed))
        for key in ("prayer_beads", "gourd_seeds"):
            assert before[key] == after[key]


@pytest.mark.parametrize(
    ("beaten", "up_next"),
    [
        ([], {"gyoubu"}),
        (["gyoubu"], {"genichiro"}),
        (["gyoubu", "genichiro"], set(MIDDLE)),
        (["gyoubu", "genichiro", "guardian_ape"], {MIDDLE[0], MIDDLE[2]}),
        (["genichiro"], set(MIDDLE)),
        ([MIDDLE[0]], {"genichiro"}),
        (["gyoubu", *MIDDLE], {"genichiro"}),
        (MIDDLE, {"genichiro"}),
        (["genichiro", *MIDDLE], set()),
        (["headless_ape"], {"genichiro"}),
        (["lady_butterfly"], {"gyoubu"}),
        (BEFORE_CHOICE, set()),
        ([*BEFORE_CHOICE, *LOYAL[:1]], {LOYAL[1]}),
        ([*BEFORE_CHOICE, *LOYAL[:2]], {LOYAL[2]}),
        ([*BEFORE_CHOICE, *LOYAL[:3]], {LOYAL[3]}),
        ([*BEFORE_CHOICE, *LOYAL], set()),
        ([*BEFORE_CHOICE, "emma"], {"isshin_ashina"}),
        ([*BEFORE_CHOICE, *SHURA], set()),
    ],
)
def test_up_next(beaten: list[str], up_next: set[str]) -> None:
    assert having("next", *beaten) == up_next


@pytest.mark.parametrize("later", ["genichiro", *MIDDLE, "headless_ape"])
def test_gyoubu_is_unknown_once_the_story_is_past_him(later: str) -> None:
    status = statuses(later)
    assert status["gyoubu"] == "unknown"
    assert status["genichiro"] == ("beaten" if later == "genichiro" else "next")
    assert get_playthrough(slot(later))["route"] == "open"


def test_optional_bosses_are_never_required() -> None:
    assert having("optional") == {"lady_butterfly", "headless_ape"}
    done = [*BEFORE_CHOICE, *LOYAL]
    assert having("optional", *done) == {"lady_butterfly", "headless_ape", "demon_of_hatred"}


@pytest.mark.parametrize("beaten", [[], BEFORE_CHOICE])
def test_open_choice_closes_nothing(beaten: list[str]) -> None:
    run = get_playthrough(slot(*beaten))
    assert run["route"] == "open"
    assert run["choice_next"] is (beaten == BEFORE_CHOICE)
    assert "can't be read" in run["choice"]["detail"]
    assert having("choice", *beaten) == LOYAL_ONLY | set(SHURA)
    assert not having("closed", *beaten)


@pytest.mark.parametrize("boss", SHURA)
def test_shura_route_closes_the_loyal_bosses(boss: str) -> None:
    assert having("closed", *BEFORE_CHOICE, boss) == LOYAL_ONLY


def test_loyal_route_closes_the_shura_bosses() -> None:
    assert having("closed", *BEFORE_CHOICE, "great_shinobi_owl") == set(SHURA)


def test_only_the_last_boss_of_a_route_finishes_it() -> None:
    for route in (LOYAL, SHURA):
        assert not get_playthrough(slot(*BEFORE_CHOICE, *route[:-1]))["finished"]
        assert get_playthrough(slot(*BEFORE_CHOICE, *route))["finished"]


def test_owl_father_is_disputed_after_the_dragon() -> None:
    assert statuses(*BEFORE_CHOICE, *LOYAL[:2])["owl_father"] == "optional"
    run = get_playthrough(slot(*BEFORE_CHOICE, *LOYAL[:3]))
    row = next(row for row in run["bosses"] if row["id"] == "owl_father")
    assert row["status"] == "maybe_closed"
    assert "disagree" in row["warning"]["detail"]
    assert statuses(*BEFORE_CHOICE, *LOYAL[:3], "owl_father")["owl_father"] == "beaten"


@pytest.mark.parametrize("loyal", sorted(LOYAL_ONLY))
@pytest.mark.parametrize("shura", SHURA)
def test_bosses_from_both_routes_prove_nothing(loyal: str, shura: str) -> None:
    beaten = {"gyoubu", loyal, shura}
    run = get_playthrough(slot(*beaten))
    status = {row["id"]: row["status"] for row in run["bosses"]}
    assert {id for id, value in status.items() if value == "beaten"} == beaten
    assert {value for id, value in status.items() if id not in beaten} == {"unknown"}
    assert run["route"] is run["choice"] is None
    assert not run["finished"] and not run["choice_next"]


@pytest.mark.parametrize(
    ("boss", "up_next", "passed"),
    [
        ("owl_father", {LOYAL[1]}, LOYAL[:1]),
        ("true_corrupted_monk", {LOYAL[2]}, LOYAL[:1]),
        ("divine_dragon", {LOYAL[3]}, LOYAL[:2]),
        ("demon_of_hatred", {LOYAL[3]}, LOYAL[:3]),
        ("isshin_sword_saint", set(), LOYAL[:3]),
    ],
)
def test_loyal_boss_without_owl_proves_the_route(
    boss: str, up_next: set[str], passed: list[str]
) -> None:
    beaten = [*BEFORE_CHOICE, boss]
    run = get_playthrough(slot(*beaten))
    assert run["route"] == "loyal"
    assert run["finished"] is (boss == "isshin_sword_saint")
    assert having("closed", *beaten) == set(SHURA)
    assert having("next", *beaten) == up_next
    assert having("unknown", *beaten) == set(passed)


@pytest.mark.parametrize("unreadable", FLAGS)
@pytest.mark.parametrize("beaten", [[], [*BEFORE_CHOICE, *LOYAL], [*BEFORE_CHOICE, *SHURA]])
def test_one_unreadable_flag_prevents_claims(
    monkeypatch: pytest.MonkeyPatch, unreadable: str, beaten: list[str]
) -> None:
    def read(data: bytes, flag: int) -> bool | None:
        return None if flag == FLAGS[unreadable] else read_flag(data, flag)

    monkeypatch.setattr(playthrough, "read_flag", read)
    run = get_playthrough(slot(*beaten))
    assert {row["status"] for row in run["bosses"]} <= {"beaten", "unknown"}
    assert run["route"] is None
    assert not run["finished"] and not run["choice_next"]


def test_run_lines_do_not_name_the_choice() -> None:
    dragon = [*BEFORE_CHOICE, *LOYAL[:3]]
    for beaten in ([], dragon, [*BEFORE_CHOICE, "emma"]):
        run = get_playthrough(slot(*beaten))
        for warning in [run["choice"], *(row["warning"] for row in run["bosses"])]:
            if warning:
                assert not re.search("owl|shura|dragon|bell", warning["summary"], re.IGNORECASE)


@pytest.mark.parametrize("length", [0, 0x334, 0x4B4 + 36, 0x4B4 + 39])
def test_short_data_is_unknown(length: int) -> None:
    data = slot(*FLAGS)[:length]
    run = get_playthrough(data)
    assert {row["status"] for row in run["bosses"]} == {"unknown"}
    assert not run["finished"] and not run["choice_next"] and run["choice"] is None
    assert set(account(data).values()) == {None}


def test_missing_inventory_is_unknown_unless_the_flag_is_set() -> None:
    for length in (0x4B4 + 40, INVENTORY_START, INVENTORY_START + 20):
        assert set(account(slot()[:length]).values()) == {None}
        beaten = account(slot("emma")[:length])
        assert beaten == {"corrupted_monk_ghost": None, "headless_ape": None, "emma": True}


@pytest.mark.parametrize(
    ("boss", "items"),
    [
        ("corrupted_monk_ghost", (5205, 5305)),
        ("headless_ape", (5213, 5313)),
        ("emma", (5212, 5312)),
    ],
)
def test_untracked_bosses_come_from_the_save(boss: str, items: tuple[int, int]) -> None:
    others = dict.fromkeys(("corrupted_monk_ghost", "headless_ape", "emma"), False)
    assert account(slot()) == others
    assert account(slot(), slot(boss)) == others | {boss: True}
    for item in items:
        assert account(slot(items=(item,), ng=1), slot()) == others | {boss: True}


def test_one_unreadable_character_is_not_reported_as_not_beaten() -> None:
    assert account()["emma"] is None
    assert account(slot(), b"")["emma"] is None
    assert account(slot("emma"), b"")["emma"] is True


def test_new_game_plus_restarts_the_run_and_keeps_the_kills() -> None:
    fresh = slot("gyoubu", items=tuple(range(5300, 5314)), ng=4)
    run = {row["id"]: row["status"] for row in get_playthrough(fresh)["bosses"]}
    assert [id for id, status in run.items() if status == "beaten"] == ["gyoubu"]
    assert run["emma"] == "choice"
    assert set(account(fresh).values()) == {True}


def test_characters_keep_their_own_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    data = bytearray(0xA00484 + 10)
    data[0] = data[0xA00484] = data[0xA00484 + 2] = 1
    data[0x310 : 0x310 + SLOT_SIZE] = slot(*BEFORE_CHOICE, *SHURA)
    start = 0x310 + 2 * 0x100010
    data[start : start + SLOT_SIZE] = slot("gyoubu", ng=2)
    save = tmp_path / "S0000.sl2"
    save.write_bytes(data)
    old_ticks = tmp_path / "boss_state.json"
    old_ticks.write_text('{"1": {"headless_ape": true}}')
    state = tmp_path / "state.json"
    monkeypatch.setattr(tracker, "OUTPUT_PATH", state)
    monkeypatch.setattr(server, "STATE_PATH", state)
    monkeypatch.setattr(server, "SLOT_NAMES_PATH", tmp_path / "names.json")
    monkeypatch.setattr(server.app_settings, "save_path", lambda: None)
    tracker.update_snapshot(save, None)

    body = server.app.test_client().get("/api/state").get_json()
    runs = {id: entry["report"]["playthrough"] for id, entry in body["slots"].items()}
    assert (runs["0"]["route"], runs["2"]["route"]) == ("shura", "open")
    assert body["slots"]["2"]["stats"]["ng_plus"] == 2
    defeated = {row["id"]: row["defeated"] for row in body["bosses"]["required"]}
    assert defeated["emma"] is True
    assert defeated["headless_ape"] is False
    assert defeated["gyoubu"] is None
    assert json.loads(old_ticks.read_text()) == {"1": {"headless_ape": True}}
    assert server.app.test_client().post("/api/bosses", json={}).status_code == 405

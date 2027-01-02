import json
import re
from pathlib import Path

import pytest

from sekiro_tracker import characters, quantity_targets, server, tracker
from sekiro_tracker.bead_map import CHEST, PRAYER_BEADS, REGIONS
from sekiro_tracker.boss_map import HIDDEN_BOSSES, REQUIRED_BOSSES, get_account_bosses
from sekiro_tracker.endings import ENDINGS
from sekiro_tracker.gourd_map import GOURD_SEEDS
from sekiro_tracker.idol_map import AREAS
from sekiro_tracker.material_map import ATTENDANT_NOTE, MATERIALS
from sekiro_tracker.quantity_targets import QUANTITY_TARGETS, QuantityTarget, get_quantity_state
from sekiro_tracker.route_warnings import (
    CHOICE_OPEN,
    OWL_FATHER,
    OWL_FATHER_LATE,
    PURIFICATION_ENDING,
    RETURN_ENDING,
    SHURA_ENDING,
)

LAPIS = 6400
SCALE = 10000
ORIGINAL_IDS = {
    "return": "genichiro key_items persimmon sweet_rice_balls illusory_hall dragons_return "
    "serpent_viscera frozen_tears divine_dragon isshin choice",
    "purification": "genichiro key_items tomoes_note owl_father isshin choice",
    "severance": "genichiro key_items choice isshin final_choice",
    "shura": "genichiro key_items trigger final_boss",
}
ORIGINAL = [f"{ending}_{step}" for ending, steps in ORIGINAL_IDS.items() for step in steps.split()]
BOSSES = {boss.id: boss for boss in REQUIRED_BOSSES + HIDDEN_BOSSES}


def held(monkeypatch: pytest.MonkeyPatch, **amounts: int) -> dict[str, dict]:
    owned = {
        LAPIS: amounts.get("lapis", 0),
        SCALE: amounts.get("scales", 0),
        2920: amounts.get("text", 0),
    }
    monkeypatch.setattr(
        quantity_targets, "get_good_quantity", lambda _data, item: owned.get(item, 0)
    )
    return get_quantity_state(b"")


@pytest.mark.parametrize("amount", [0, 10, 42, 99])
def test_held_materials_never_report_completion(
    monkeypatch: pytest.MonkeyPatch, amount: int
) -> None:
    state = held(monkeypatch, lapis=amount, scales=amount)
    for name in ("Lapis Lazuli", "Treasure Carp Scale"):
        assert state[name]["have"] == amount
        assert "complete" not in state[name]
        assert "target" not in state[name]


def test_new_material_is_treated_as_held(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(quantity_targets, "QUANTITY_TARGETS", [QuantityTarget("Scrap Iron", 1)])
    monkeypatch.setattr(quantity_targets, "get_good_quantity", lambda *_: 500)
    assert "complete" not in get_quantity_state(b"")["Scrap Iron"]


def test_spending_only_changes_the_held_amount(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture,
    tmp_path: Path,
    synthetic_save: bytes,
) -> None:
    before = held(monkeypatch, lapis=10, scales=42, text=1)
    after = held(monkeypatch, lapis=0, scales=1, text=1)
    for state in (before, after):
        state["Lapis Lazuli"].pop("have")
        state["Treasure Carp Scale"].pop("have")
    assert before == after
    assert before["Shinobi Esoteric Text"]["complete"] is True
    assert before["Mushin Esoteric Text"]["complete"] is False

    save = tmp_path / "S0000.sl2"
    save.write_bytes(synthetic_save)
    monkeypatch.setattr(tracker, "OUTPUT_PATH", tmp_path / "state.json")
    held(monkeypatch, lapis=10, scales=42, text=1)
    tracker.update_snapshot(save, None)
    texts = sum(1 for item in QUANTITY_TARGETS if item.checkbox)
    assert f"1 / {texts} texts and ninjutsu found" in capsys.readouterr().out


def test_existing_ending_ids_keep_their_order() -> None:
    current = [req.id for ending in ENDINGS for req in ending.requirements]
    assert len(current) == len(set(current))
    assert [id for id in current if id in ORIGINAL] == ORIGINAL


def test_saved_ticks_survive_and_new_steps_start_open(tmp_path: Path) -> None:
    path = tmp_path / characters.OLD_ENDINGS
    saved = json.dumps(dict.fromkeys(ORIGINAL, True))
    path.write_text(saved)
    slots = {"0": {"stats": {}}}
    characters.update(tmp_path, "1", slots)
    ticked = characters.show(tmp_path, "1", slots)["characters"]["0"]["endings"]
    assert set(ticked) == {*ORIGINAL, "purification_bell_charm"}
    endings = server.app.test_client().get("/api/endings").get_json()["endings"]
    assert sum(len(ending["requirements"]) for ending in endings) > len(ORIGINAL)
    assert path.read_text() == saved
    assert all(ending["warning"]["detail"] for ending in endings)


def test_warning_lines_do_not_name_the_choice() -> None:
    warnings = [boss.warning for boss in BOSSES.values() if boss.warning] + [
        e.warning for e in ENDINGS
    ]
    for warning in warnings:
        assert not re.search("owl|shura|dragon|kuro|bell|iron code", warning.summary, re.IGNORECASE)
        assert "Owl" in warning.detail or warning is SHURA_ENDING


def test_disputed_tips_say_so() -> None:
    steps = {req.id: req.text for ending in ENDINGS for req in ending.requirements}
    castle = next(area for area in AREAS if area.id == "castle")
    disputed = [
        OWL_FATHER.detail,
        OWL_FATHER_LATE.detail,
        PURIFICATION_ENDING.detail,
        RETURN_ENDING.detail,
        steps["shura_key_items"],
        BOSSES["great_serpent"].tip,
        castle.note,
        ATTENDANT_NOTE,
    ]
    for text in disputed:
        assert re.search(
            "guides? (say|says|don't agree|disagree)|sources disagree|some players|nobody knows",
            text,
            re.I,
        )
    carp = BOSSES["great_colored_carp"].tip
    for fact in ("Truly Precious Bait", "Feeding Grounds", "whisker", "Watering Hole"):
        assert fact in carp
    assert "achievement" not in carp
    assert "rest and try again" in steps["purification_kuro"]


def test_short_warnings_keep_the_deadlines_and_the_cost() -> None:
    for warning in (OWL_FATHER, PURIFICATION_ENDING):
        for fact in ("Father's Bell Charm", "Divine Dragon", "two prayer beads"):
            assert fact in warning.detail
    assert "Divine Child's steps before you beat the Divine Dragon" in RETURN_ENDING.detail
    for fact in (
        "Fountainhead Palace",
        "other three endings",
        "every Lapis Lazuli",
        "seven boss achievements",
        "one gourd seed",
        "eight prayer beads",
        "miss Emma and Isshin Ashina",
    ):
        assert fact in CHOICE_OPEN.detail


def test_names_and_places_are_clean_and_consistent() -> None:
    rows = PRAYER_BEADS + GOURD_SEEDS
    texts = [text for row in rows for text in (row.name, row.region)]
    texts += [req.text for ending in ENDINGS for req in ending.requirements]
    texts += [
        text for boss in BOSSES.values() for text in (boss.name, boss.region, boss.note, boss.tip)
    ]
    texts += [p.name for m in MATERIALS.values() for places in m.values() for p in places]
    for text in texts:
        assert text == " ".join(text.split())
        assert not re.search("Dusk|Night|Owls|Way of Tomoe|Illusory", text)
    assert len({(row.name, row.region) for row in PRAYER_BEADS}) == 40
    assert len({row.notes for row in PRAYER_BEADS}) == 40
    regions = [row.region for row in PRAYER_BEADS]
    assert list(dict.fromkeys(regions)) == list(REGIONS)
    assert BOSSES["owl_father"].region in REGIONS
    kawarada = {row.event_flag_id: (row.name, row.region) for row in rows if "Kawarada" in row.name}
    assert kawarada == dict.fromkeys((6723, 6760), ("General Naomori Kawarada", "Ashina Outskirts"))
    chests = {row.event_flag_id for row in PRAYER_BEADS if row.source == CHEST}
    assert chests == {6788, 6789, 6790, 6796, 6797}


def test_boss_guidance() -> None:
    for id in ("great_shinobi_owl", "owl_father", "demon_of_hatred", "great_colored_carp", "emma"):
        assert BOSSES[id].warning
    owl_father = BOSSES["owl_father"].warning
    assert owl_father and "Divine Dragon" in owl_father.detail
    assert BOSSES["guardian_ape_severed"].region == "Ashina Depths"
    assert "Mortal Blade" not in BOSSES["great_serpent"].note
    rows = {row["id"]: row for row in get_account_bosses(None, [])["required"]}
    assert rows["gyoubu"]["warning"] is None
    for boss in REQUIRED_BOSSES + HIDDEN_BOSSES:
        assert len(boss.note) <= 45, "a longer note belongs in the opened tip"
    assert all(boss.tip for boss in HIDDEN_BOSSES)
    assert set(rows["emma"]["warning"]) == {"summary", "detail"}

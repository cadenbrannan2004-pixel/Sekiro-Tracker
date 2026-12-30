import json
import re
from pathlib import Path

import pytest

from sekiro_tracker import quantity_targets, server, tracker
from sekiro_tracker.boss_map import HIDDEN_BOSSES, REQUIRED_BOSSES, get_account_bosses
from sekiro_tracker.endings import ENDINGS
from sekiro_tracker.quantity_targets import QUANTITY_TARGETS, QuantityTarget, get_quantity_state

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


def test_saved_ticks_survive_and_new_steps_start_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "ending_state.json"
    saved = json.dumps(dict.fromkeys(ORIGINAL, True))
    path.write_text(saved)
    monkeypatch.setattr(server, "ENDING_STATE_PATH", path)
    endings = server.app.test_client().get("/api/endings").get_json()["endings"]
    steps = {req["id"]: req["checked"] for ending in endings for req in ending["requirements"]}
    assert {id for id, checked in steps.items() if checked} == set(ORIGINAL)
    assert len(steps) > len(ORIGINAL)
    assert path.read_text() == saved
    assert all(ending["warning"]["detail"] for ending in endings)


def test_warning_lines_do_not_name_the_choice() -> None:
    warnings = [boss.warning for boss in BOSSES.values() if boss.warning] + [
        e.warning for e in ENDINGS
    ]
    for warning in warnings:
        assert not re.search("owl|shura|dragon|kuro|bell|iron code", warning.summary, re.IGNORECASE)
        assert "Owl" in warning.detail


def test_boss_guidance() -> None:
    for id in ("great_shinobi_owl", "owl_father", "demon_of_hatred", "great_colored_carp", "emma"):
        assert BOSSES[id].warning
    owl_father = BOSSES["owl_father"].warning
    assert owl_father and "Divine Dragon" in owl_father.detail
    assert BOSSES["guardian_ape_severed"].region == "Ashina Depths"
    assert "Mortal Blade" not in BOSSES["great_serpent"].note
    rows = {row["id"]: row for row in get_account_bosses(None, [])["required"]}
    assert rows["gyoubu"]["warning"] is None
    assert set(rows["emma"]["warning"]) == {"summary", "detail"}

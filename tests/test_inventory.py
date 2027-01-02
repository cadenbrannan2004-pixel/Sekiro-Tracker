import struct
from unittest.mock import Mock

import pytest
from save_layout import CARRIED, GOOD, KEY_ITEMS, SLOT_SIZE, STORAGE, WEAPON, blank_slot, put_item

from sekiro_tracker import inventory_reader
from sekiro_tracker.achievements import build_report
from sekiro_tracker.inventory_reader import find_inventory_shift, get_good_quantity
from sekiro_tracker.prosthetic_map import PROSTHETIC_TOOLS

LAYOUTS = ["old", "new"]
UPGRADES = {tool.name: tool.upgrades for tool in PROSTHETIC_TOOLS}


def tools(data: bytes) -> dict:
    return build_report(data)["prosthetic_tools"]


@pytest.mark.parametrize("layout", LAYOUTS)
def test_tools_and_upgrades_are_read_in_both_layouts(layout) -> None:
    data = blank_slot(layout)
    for item in (70000, 70100, 70200, 75000):
        put_item(data, CARRIED[layout], WEAPON, item)
    state = tools(bytes(data))
    owned = {name for name, has in state["owned"].items() if has}
    assert owned == {"Loaded Shuriken", "Sabimaru"}
    assert set(state["missing"]) == set(UPGRADES) - owned
    assert state["upgrades"]["Loaded Shuriken"] == {"have": 2, "total": 5}
    assert state["upgrades"]["Sabimaru"] == {"have": 0, "total": 3}


@pytest.mark.parametrize("layout", LAYOUTS)
def test_every_tool_and_upgrade(layout) -> None:
    data = blank_slot(layout)
    for tool in PROSTHETIC_TOOLS:
        for item in (tool.item_id, *tool.upgrade_ids):
            put_item(data, CARRIED[layout], WEAPON, item)
    state = tools(bytes(data))
    assert set(state["owned"].values()) == {True} and state["missing"] == []
    assert {name: row["have"] for name, row in state["upgrades"].items()} == UPGRADES
    assert sum(UPGRADES.values()) == 30


@pytest.mark.parametrize("layout", LAYOUTS)
def test_items_outside_the_inventory_are_not_owned(layout) -> None:
    data = blank_slot(layout)
    put_item(data, 0x35F00, WEAPON, 70000)
    put_item(data, CARRIED[layout], GOOD, 71000)
    assert set(tools(bytes(data))["owned"].values()) == {False}


@pytest.mark.parametrize("layout", LAYOUTS)
def test_goods_are_added_up_once_across_all_lists(layout) -> None:
    data = blank_slot(layout)
    for start, amount in ((CARRIED, 3), (KEY_ITEMS, 5), (STORAGE, 7)):
        put_item(data, start[layout], GOOD, 6400, amount)
    put_item(data, CARRIED[layout], GOOD, 2100)
    assert get_good_quantity(bytes(data), 6400) == 15
    quantities = build_report(bytes(data))["quantity_targets"]
    assert quantities["Lapis Lazuli"]["have"] == 15
    assert quantities["Bloodsmoke Ninjutsu"]["complete"] is True
    assert quantities["Puppeteer Ninjutsu"]["complete"] is False


def broken(kind: str) -> bytes:
    data = blank_slot()
    put_item(data, CARRIED["new"], WEAPON, 70000)
    put_item(data, CARRIED["new"], GOOD, 6400, 4)
    if kind == "blank":
        return bytes(SLOT_SIZE)
    if kind == "short":
        return bytes(data[:0x90000])
    offset, value = {
        "player section": (0x33F8C, 999),
        "next section": (0x355F4, 999),
        "inventory size": (0x355FC, 0x6C190),
        "huge size": (0x33F94, 0xFFFFFFFF),
        "unknown size": (0x33F94, 0x700),
    }[kind]
    struct.pack_into("<I", data, offset, value)
    return bytes(data)


@pytest.mark.parametrize(
    "kind",
    [
        "blank",
        "short",
        "player section",
        "next section",
        "inventory size",
        "huge size",
        "unknown size",
    ],
)
def test_an_unrecognized_layout_is_unknown(kind: str) -> None:
    data = broken(kind)
    assert find_inventory_shift(data) is None
    report = build_report(data)
    state = report["prosthetic_tools"]
    assert set(state["owned"].values()) == {None} and state["missing"] == []
    assert {row["have"] for row in state["upgrades"].values()} == {None}
    for row in report["quantity_targets"].values():
        assert row["have"] is None
        assert not row["checkbox"] or row["complete"] is None
    assert set(report["boss_kills"].values()) == {None}


def test_a_new_section_size_still_leads_to_the_inventory() -> None:
    data = bytearray(SLOT_SIZE)
    struct.pack_into("<III", data, 0x33F8C, 1002, 107, 0x1700)
    struct.pack_into("<III", data, 0x33F8C + 0x20 + 0x1700, 1003, 101, 0x6C18C)
    put_item(data, CARRIED["new"] + 0xB8, WEAPON, 73000)
    assert tools(bytes(data))["owned"]["Loaded Axe"] is True


def test_each_character_is_scanned_once_and_never_mixed_up(monkeypatch: pytest.MonkeyPatch) -> None:
    inventory_reader.read_items.cache_clear()
    scan = Mock(wraps=inventory_reader.parse_region)
    monkeypatch.setattr(inventory_reader, "parse_region", scan)
    saves = []
    for amount in (4, 9):
        data = blank_slot()
        put_item(data, CARRIED["new"], GOOD, 6400, amount)
        saves.append(bytes(data))
    held = [
        build_report(save)["quantity_targets"]["Lapis Lazuli"]["have"]
        for save in (*saves, broken("blank"), saves[0])
    ]
    assert held == [4, 9, None, 4]
    assert scan.call_count == 3 * 3

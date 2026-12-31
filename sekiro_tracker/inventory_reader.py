"""
inventory_reader.py

Parses the confirmed inventory array (goods + weapons + armor), ported
from alfizari/Sekiro-Save-Editor's main_no_ai.py and changed for this
project. Apache License 2.0, see THIRD_PARTY_NOTICES.txt.

"""

import struct
from dataclasses import dataclass

INVENTORY_START = 0x8F70C
INVENTORY_LENGTH = 0x7000

STORAGE_START = 0x987A0
STORAGE_LENGTH = 0x9000

KEY_ITEMS_START = 0x9670C
KEY_ITEMS_LENGTH = 0x2000

RECORD_SIZE = 16

PLAYER_DATA_SECTION_START = 0x33F8C
PLAYER_DATA_SECTION_ID = 1002
INVENTORY_SECTION_START = 0x355F4
INVENTORY_SECTION_ID = 1003
INVENTORY_SECTION_SIZE = 0x6C18C
SECTION_HEADER_SIZE = 0x20

ITEM_TYPE_EMPTY = 0x00000000
ITEM_TYPE_WEAPON = 0x80000000
ITEM_TYPE_ARMOR = 0x90000000
ITEM_TYPE_GOOD = 0xB0000000

ID_MASK = 0x00FFFFFF


@dataclass
class InventoryRecord:
    gaitem_handle: int
    item_id: int
    quantity: int
    index: int
    offset: int

    @property
    def type_bits(self) -> int:
        return self.gaitem_handle & 0xF0000000

    @property
    def clean_item_id(self) -> int:
        return self.item_id & ID_MASK


def parse_region(slot_data: bytes, start: int, length: int) -> list[InventoryRecord]:
    records = []
    offset = start
    end = start + length
    while offset < end:
        gaitem_handle, item_id, quantity, index = struct.unpack_from(
            "<IIII", slot_data, offset
        )
        records.append(InventoryRecord(gaitem_handle, item_id, quantity, index, offset))
        offset += RECORD_SIZE
    return records


def find_inventory_shift(slot_data: bytes) -> int | None:
    try:
        section_id, _, size = struct.unpack_from("<III", slot_data, PLAYER_DATA_SECTION_START)
        if section_id != PLAYER_DATA_SECTION_ID:
            return None
        start = PLAYER_DATA_SECTION_START + SECTION_HEADER_SIZE + size
        section_id, _, size = struct.unpack_from("<III", slot_data, start)
    except struct.error:
        return None
    if section_id != INVENTORY_SECTION_ID or size != INVENTORY_SECTION_SIZE:
        return None
    if start + SECTION_HEADER_SIZE + size > len(slot_data):
        return None
    return start - INVENTORY_SECTION_START


def parse_inventory(slot_data: bytes) -> list[InventoryRecord] | None:
    shift = find_inventory_shift(slot_data)
    if shift is None:
        return None
    return parse_region(slot_data, INVENTORY_START + shift, INVENTORY_LENGTH)


def parse_all_goods_regions(slot_data: bytes) -> list[InventoryRecord] | None:
    shift = find_inventory_shift(slot_data)
    if shift is None:
        return None
    return (
        parse_region(slot_data, INVENTORY_START + shift, INVENTORY_LENGTH)
        + parse_region(slot_data, STORAGE_START + shift, STORAGE_LENGTH)
        + parse_region(slot_data, KEY_ITEMS_START + shift, KEY_ITEMS_LENGTH)
    )


def get_good_quantity(slot_data: bytes, item_id: int) -> int | None:
    records = parse_all_goods_regions(slot_data)
    if records is None:
        return None
    return sum(record.quantity for record in records
               if record.type_bits == ITEM_TYPE_GOOD and record.clean_item_id == item_id)


def owned_weapon_ids(slot_data: bytes) -> set[int] | None:
    records = parse_inventory(slot_data)
    if records is None:
        return None
    return {record.clean_item_id for record in records if record.type_bits == ITEM_TYPE_WEAPON}

"""
inventory_reader.py

Parses the confirmed inventory array (goods + weapons + armor), ported
from alfizari/Sekiro-Save-Editor's main_no_ai.py.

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


def parse_inventory(slot_data: bytes) -> list[InventoryRecord]:
    return parse_region(slot_data, INVENTORY_START, INVENTORY_LENGTH)


def parse_all_goods_regions(slot_data: bytes) -> list[InventoryRecord]:
    return (
        parse_region(slot_data, INVENTORY_START, INVENTORY_LENGTH)
        + parse_region(slot_data, STORAGE_START, STORAGE_LENGTH)
        + parse_region(slot_data, KEY_ITEMS_START, KEY_ITEMS_LENGTH)
    )


def get_good_quantity(slot_data: bytes, item_id: int) -> int:
    total = 0
    for record in parse_all_goods_regions(slot_data):
        if record.type_bits == ITEM_TYPE_GOOD and record.clean_item_id == item_id:
            total += record.quantity
    return total


def owned_weapon_ids(slot_data: bytes) -> set[int]:
    return {record.clean_item_id for record in parse_inventory(slot_data)
            if record.type_bits == ITEM_TYPE_WEAPON}


def owns_weapon(slot_data: bytes, item_id: int) -> bool:
    for record in parse_inventory(slot_data):
        if record.type_bits == ITEM_TYPE_WEAPON and record.clean_item_id == item_id:
            return True
    return False

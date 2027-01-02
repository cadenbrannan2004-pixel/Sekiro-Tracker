"""
Offsets adapted from alfizari/Sekiro-Save-Editor and changed for this project.
Apache License 2.0, see THIRD_PARTY_NOTICES.txt.
"""

import struct

from .inventory_reader import get_good_quantity

STEAM_ID_OFFSET = 0x33E54
ATTACK_OFFSET = 0x3449C
NG_PLUS_OFFSET = 0x33F34
PLAY_TIME_OFFSET = 0x33F80
GUARD_OFFSET = 0x34488
EMBLEM_OFFSET = 0x3459A
HP_OFFSET = 0x3446C
SOULS_OFFSET = 0x344D0
SKILL_POINT_ITEM = 1200


def read_stats(slot_data: bytes) -> dict:
    stats = {"skill_points": get_good_quantity(slot_data, SKILL_POINT_ITEM)}
    try:
        stats["steam_id"] = struct.unpack_from("<Q", slot_data, STEAM_ID_OFFSET)[0]
        stats["attack"] = struct.unpack_from("<B", slot_data, ATTACK_OFFSET)[0]
        stats["ng_plus"] = struct.unpack_from("<B", slot_data, NG_PLUS_OFFSET)[0]
        stats["play_time"] = struct.unpack_from("<I", slot_data, PLAY_TIME_OFFSET)[0]
        stats["guard"] = struct.unpack_from("<I", slot_data, GUARD_OFFSET)[0]
        stats["emblems"] = struct.unpack_from("<B", slot_data, EMBLEM_OFFSET)[0]
        stats["hp"] = struct.unpack_from("<I", slot_data, HP_OFFSET)[0]
        stats["sen"] = struct.unpack_from("<I", slot_data, SOULS_OFFSET)[0]
    except struct.error:
        pass
    return stats

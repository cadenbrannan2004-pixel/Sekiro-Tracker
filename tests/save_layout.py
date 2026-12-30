import struct
from typing import Literal

SLOT_SIZE = 0x100000
Layout = Literal["old", "new"]
PLAYER_DATA: dict[Layout, tuple[int, int]] = {"old": (105, 0x638), "new": (106, 0x1648)}
CARRIED: dict[Layout, int] = {"old": 0x8E6FC, "new": 0x8F70C}
KEY_ITEMS: dict[Layout, int] = {"old": 0x956FC, "new": 0x9670C}
STORAGE: dict[Layout, int] = {"old": 0x97790, "new": 0x987A0}
WEAPON, GOOD = 0x80800000, 0xB0000000


def blank_slot(layout: Layout = "new") -> bytearray:
    data = bytearray(SLOT_SIZE)
    version, size = PLAYER_DATA[layout]
    struct.pack_into("<III", data, 0x33F8C, 1002, version, size)
    struct.pack_into("<III", data, 0x33F8C + 0x20 + size, 1003, 101, 0x6C18C)
    return data


def put_item(data: bytearray, start: int, kind: int, item: int, amount: int = 1) -> None:
    index = next(i for i in range(0x200) if not any(data[start + i * 16 : start + i * 16 + 16]))
    struct.pack_into("<IIII", data, start + index * 16, kind | index, item, amount, index)

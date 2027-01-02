"""
Offsets adapted from alfizari/Sekiro-Save-Editor and changed for this project.
Apache License 2.0, see THIRD_PARTY_NOTICES.txt.
"""

import os
import struct
from pathlib import Path

from .steam_achievements import active_steam_id64, is_steam_id64

SLOT_SIZE = 0x100000
SLOT_STRIDE = 0x100010
HEADER_SIZE = 0x300
FIRST_SLOT_OFFSET = 0x310
NUM_SLOTS = 10
ACTIVE_FLAGS_OFFSET = 0xA00484
MAX_SAVE_SIZE = 16 * 1024 * 1024


def default_save_folder() -> Path | None:
    appdata = os.environ.get("APPDATA")
    return Path(appdata) / "Sekiro" if appdata else None


def default_save_path() -> Path | None:
    root = default_save_folder()
    if root is None or not root.exists():
        return None

    active = active_steam_id64()
    if active is not None:
        candidate = root / str(active) / "S0000.sl2"
        if candidate.exists():
            return candidate

    saves = [d / "S0000.sl2" for d in root.iterdir() if (d / "S0000.sl2").exists()]
    return max(saves, key=lambda p: p.stat().st_mtime, default=None)


def may_be_active(account: str | None) -> bool:
    active = active_steam_id64()
    return active is None or str(active) == account


def save_owner_steam_id64(save_path: Path) -> int | None:
    name = save_path.parent.name
    owner = int(name) if name.isdecimal() else 0
    return owner if is_steam_id64(owner) else None


def read_save_file(path: Path) -> bytes:
    with open(path, "rb") as f:
        if os.fstat(f.fileno()).st_size > MAX_SAVE_SIZE:
            raise ValueError("save file is too big")
        return f.read(MAX_SAVE_SIZE)


def is_sekiro_save(path: Path) -> bool:
    try:
        with open(path, "rb") as f:
            header = f.read(HEADER_SIZE)
        if header[:4] != b"BND4" or header[0x48:0x50] != SLOT_STRIDE.to_bytes(8, "little"):
            return False
        find_active_slots(read_save_file(path))
    except (OSError, ValueError):
        return False
    return True


def extract_slot(full_save_data: bytes, slot_index: int) -> bytes:
    if not (0 <= slot_index < NUM_SLOTS):
        raise ValueError(f"slot_index must be 0-{NUM_SLOTS - 1}")
    start = FIRST_SLOT_OFFSET + slot_index * SLOT_STRIDE
    return full_save_data[start : start + SLOT_SIZE]


def find_active_slots(full_save_data: bytes) -> list[int]:
    flags = full_save_data[ACTIVE_FLAGS_OFFSET : ACTIVE_FLAGS_OFFSET + NUM_SLOTS]
    if len(flags) != NUM_SLOTS or not any(full_save_data[:HEADER_SIZE]):
        raise ValueError("save file is incomplete")
    if max(flags) > 1:
        raise ValueError("save file is damaged")
    return [i for i, flag in enumerate(flags) if flag == 1]

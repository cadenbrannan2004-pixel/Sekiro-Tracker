import argparse
import hashlib
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

from sekiro_tracker.save_reader import (
    ACTIVE_FLAGS_OFFSET,
    FIRST_SLOT_OFFSET,
    NUM_SLOTS,
    SLOT_STRIDE,
    extract_slot,
    find_active_slots,
    read_save_file,
)
from sekiro_tracker.stats_reader import NG_PLUS_OFFSET, STEAM_ID_OFFSET

CHECKSUM_SIZE = 0x10
MENU_START = ACTIVE_FLAGS_OFFSET - 0xD4
MENU_SIZE = 0x60000
MENU_OWNER_OFFSET = 0x24
MENU_PLAY_TIME_OFFSET = 0x108
MENU_SUMMARY_SIZE = 0x218
PLAY_TIME_OFFSET = 0x33F80
SECTION_HEADER_SIZE = 0x20
PLAYER_SECTION_ID = 1001
MAX_PLAYER_SECTION_SIZE = 0x1000


@dataclass(frozen=True)
class Slot:
    checksum_ok: bool
    ng_cycle: int
    play_time: int
    menu_play_time: int
    owner: int = field(repr=False)
    data: bytes = field(repr=False)
    player_section: bytes | None = field(repr=False)


@dataclass(frozen=True)
class Save:
    menu_ok: bool
    owner: int = field(repr=False)
    slots: dict[int, Slot]


def _u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def _u64(data: bytes, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def _checksum_ok(save: bytes, start: int, content: bytes) -> bool:
    stored = save[start - CHECKSUM_SIZE : start]
    return hashlib.md5(content, usedforsecurity=False).digest() == stored


def _player_section(slot: bytes) -> bytes | None:
    section_id, _version, size = struct.unpack_from(
        "<III", slot, STEAM_ID_OFFSET - SECTION_HEADER_SIZE
    )
    if section_id != PLAYER_SECTION_ID or not 0 < size <= MAX_PLAYER_SECTION_SIZE:
        return None
    return slot[STEAM_ID_OFFSET : STEAM_ID_OFFSET + size]


def parse_save(data: bytes) -> Save:
    if not data.startswith(b"BND4") or len(data) < MENU_START + MENU_SIZE:
        raise ValueError("not a complete Sekiro save")
    menu = data[MENU_START : MENU_START + MENU_SIZE]
    slots = {}
    for index in find_active_slots(data):
        slot = extract_slot(data, index)
        slots[index] = Slot(
            checksum_ok=_checksum_ok(data, FIRST_SLOT_OFFSET + index * SLOT_STRIDE, slot),
            ng_cycle=slot[NG_PLUS_OFFSET],
            play_time=_u32(slot, PLAY_TIME_OFFSET),
            menu_play_time=_u32(menu, MENU_PLAY_TIME_OFFSET + index * MENU_SUMMARY_SIZE),
            owner=_u64(slot, STEAM_ID_OFFSET),
            data=slot,
            player_section=_player_section(slot),
        )
    return Save(
        menu_ok=_checksum_ok(data, MENU_START, menu),
        owner=_u64(menu, MENU_OWNER_OFFSET),
        slots=slots,
    )


def interpret(before: Slot, after: Slot) -> str:
    if not before.checksum_ok or not after.checksum_ok:
        return "inconclusive, because a checksum does not match"
    if before.owner != after.owner:
        return "the slot belongs to a different account"
    if before.data == after.data:
        return "the slot data is identical"
    if after.play_time < before.play_time or after.ng_cycle < before.ng_cycle:
        return "possible slot reuse or restored backup"
    if after.ng_cycle > before.ng_cycle:
        return "possible new playthrough"
    return "no sign of slot reuse, which does not prove it is the same character"


def _yes_no(before: bool, after: bool) -> str:
    return f"before {'yes' if before else 'no'}, after {'yes' if after else 'no'}"


def _changed_fields(before: Slot, after: Slot) -> str:
    old, new = before.player_section, after.player_section
    if old is None or new is None or len(old) != len(new):
        return "unavailable, because the section layout was not recognized"
    changed = [f"0x{i:X}" for i in range(0, len(old), 4) if old[i : i + 4] != new[i : i + 4]]
    return ", ".join(changed) or "none"


def _compare_slot(before: Slot, after: Slot, old: Save, new: Save) -> list[str]:
    owner_matches = _yes_no(before.owner == old.owner, after.owner == new.owner)
    menu_agrees = _yes_no(
        before.play_time == before.menu_play_time, after.play_time == after.menu_play_time
    )
    return [
        f"  Checksum valid: {_yes_no(before.checksum_ok, after.checksum_ok)}",
        f"  Owner matches menu: {owner_matches}",
        f"  Play time change: {after.play_time - before.play_time:+d} seconds",
        f"  Play time matches menu: {menu_agrees}",
        f"  NG cycle: {before.ng_cycle} -> {after.ng_cycle}",
        f"  Changed player fields: {_changed_fields(before, after)}",
        f"  Reading: {interpret(before, after)}",
    ]


def compare(before: Save, after: Save) -> list[str]:
    lines = [
        f"Menu checksum valid: {_yes_no(before.menu_ok, after.menu_ok)}",
        f"Menu owner: {'unchanged' if before.owner == after.owner else 'changed'}",
    ]
    if not before.menu_ok or not after.menu_ok:
        lines.append("Slot occupancy may be wrong, because a menu checksum does not match")
    for index in range(NUM_SLOTS):
        old, new = before.slots.get(index), after.slots.get(index)
        if old and new:
            lines.append(f"Slot {index + 1}: occupied in both")
            lines += _compare_slot(old, new, before, after)
        elif old or new:
            lines.append(f"Slot {index + 1}: {'became empty' if old else 'became occupied'}")
    if not before.slots and not after.slots:
        lines.append("No occupied slots in either save")
    return lines


def _load(label: str, path: Path) -> Save:
    try:
        return parse_save(read_save_file(path))
    except OSError:
        sys.exit(f"Could not read the {label} save.")
    except ValueError:
        sys.exit(f"The {label} file is not a complete Sekiro save.")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Compare two copies of a Sekiro save without changing them. "
        "Output leaves out account IDs, file paths, and save contents."
    )
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args, extra = parser.parse_known_args(argv)
    if extra:
        parser.error("expected exactly two files; put quotes around paths that contain spaces")
    print("\n".join(compare(_load("before", args.before), _load("after", args.after))))


if __name__ == "__main__":
    main()

import hashlib
import struct
from pathlib import Path

import pytest

from sekiro_tracker.event_flags import BLOCK_OFFSETS
from tools import compare_saves

OWNER = 0x1122334455667788
OTHER_OWNER = 0x99AABBCCDDEEFF11
MENU = 0xA003B0
SAVE_SIZE = 0xA603B0


def seal(data: bytearray, start: int, size: int) -> None:
    data[start - 16 : start] = hashlib.md5(data[start : start + size]).digest()


def make_save(*characters: tuple[int, int, int], owner: int = OWNER, marker: int = 0) -> bytearray:
    data = bytearray(SAVE_SIZE)
    data[:4] = b"BND4"
    struct.pack_into("<Q", data, MENU + 0x24, owner)
    for index, play_time, ng_cycle in characters:
        start = 0x310 + index * 0x100010
        struct.pack_into("<III", data, start + 0x33E34, 1001, 1, 0x200)
        struct.pack_into("<Q", data, start + 0x33E54, owner)
        struct.pack_into("<I", data, start + 0x33F34, ng_cycle)
        struct.pack_into("<I", data, start + 0x33F80, play_time)
        struct.pack_into("<I", data, start + 0x33F84, marker)
        seal(data, start, 0x100000)
        data[MENU + 0xD4 + index] = 1
        struct.pack_into("<I", data, MENU + 0x108 + index * 0x218, play_time)
    seal(data, MENU, 0x60000)
    return data


def report(before: bytes | bytearray, after: bytes | bytearray) -> str:
    saves = [compare_saves.parse_save(bytes(data)) for data in (before, after)]
    return "\n".join(compare_saves.compare(*saves))


@pytest.mark.parametrize(
    ("before", "after", "reading"),
    [
        ((3, 100, 0), (3, 100, 0), "the slot data is identical"),
        ((3, 100, 0), (3, 160, 0), "no sign of slot reuse"),
        ((3, 100, 0), (3, 160, 1), "possible new playthrough"),
        ((3, 100, 0), (3, 20, 0), "possible slot reuse or restored backup"),
        ((3, 100, 1), (3, 160, 0), "possible slot reuse or restored backup"),
    ],
)
def test_reading(before: tuple[int, int, int], after: tuple[int, int, int], reading: str) -> None:
    assert f"Reading: {reading}" in report(make_save(before), make_save(after))


def test_details_and_layout() -> None:
    text = report(make_save((3, 100, 0)), make_save((3, 160, 1), marker=9))
    assert text.splitlines() == [
        "Menu checksum valid: before yes, after yes",
        "Menu owner: unchanged",
        "Slot 4: occupied in both",
        "  Checksum valid: before yes, after yes",
        "  Owner matches menu: before yes, after yes",
        "  Play time matches menu: before yes, after yes",
        "  Play time change: +60 seconds",
        "  NG cycle: 0 -> 1",
        "  Changed player fields: 0xE0, 0x12C, 0x130",
        "  Flags turned on: none",
        "  Flags turned off: none",
        "  Reading: possible new playthrough",
    ]


FLAG_POSITIONS = [
    (0, 0x34, 31),
    (6788, 0x334 + 96, 11),
    (9301, 0x4B4 + 36, 18),
    (11000450, 0xA34 + 56, 29),
    (11700451, 0x3734 + 56, 28),
    (12500627, 0x4634 + 76, 12),
    (50002040, 0x15034 + 4, 23),
    (51000280, 0x15434 + 32, 7),
    (51700920, 0x18134 + 112, 7),
    (52501999, 0x190B4 + 124, 24),
    (71501071, 0x2C1B4 + 8, 24),
    (72501021, 0x2DAB4, 10),
]


def with_flags(*flags: tuple[int, int, int]) -> bytearray:
    save = make_save((2, 100, 0))
    start = 0x310 + 2 * 0x100010
    for _flag, word, bit in flags:
        value = struct.unpack_from("<I", save, start + word)[0]
        struct.pack_into("<I", save, start + word, value | 1 << bit)
    seal(save, start, 0x100000)
    return save


@pytest.mark.parametrize("position", FLAG_POSITIONS, ids=lambda position: str(position[0]))
def test_one_changed_flag_is_named(position: tuple[int, int, int]) -> None:
    plain, changed = make_save((2, 100, 0)), with_flags(position)
    on = f"  Flags turned on: {position[0]}\n  Flags turned off: none"
    off = f"  Flags turned on: none\n  Flags turned off: {position[0]}"
    assert on in report(plain, changed)
    assert off in report(changed, plain)


def test_several_changed_flags_are_in_order() -> None:
    before = with_flags(FLAG_POSITIONS[1], FLAG_POSITIONS[4])
    after = with_flags(FLAG_POSITIONS[4], FLAG_POSITIONS[11], FLAG_POSITIONS[3])
    text = report(before, after)
    assert "  Flags turned on: 11000450, 72501021\n  Flags turned off: 6788\n" in text


def test_flag_positions_match_the_tracker() -> None:
    known = {block: compare_saves.FLAG_BLOCKS[block] for block in BLOCK_OFFSETS}
    assert known == BLOCK_OFFSETS
    starts = sorted(compare_saves.FLAG_BLOCKS.values())
    assert len(set(starts)) == len(starts) == 290
    assert min(b - a for a, b in zip(starts, starts[1:], strict=False)) == 0x80


def test_changes_outside_known_flags_are_not_listed() -> None:
    text = report(make_save((2, 100, 0)), with_flags((0, 0x534, 31), (0, 0x34 + 0x7C, 0)))
    assert "Flags turned on: none" in text


def test_occupancy_changes() -> None:
    text = report(make_save((0, 100, 0)), make_save((9, 5, 0), owner=OTHER_OWNER))
    details = [
        "  Checksum valid: yes",
        "  Owner matches menu: yes",
        "  Play time matches menu: yes",
    ]
    assert text.splitlines()[2:] == [
        "Slot 1: became empty",
        *details,
        "Slot 10: became occupied",
        *details,
    ]
    assert "No occupied slots" in report(make_save(), make_save())


def test_one_sided_owner_mismatch_is_reported() -> None:
    save = make_save((0, 100, 0))
    struct.pack_into("<Q", save, 0x310 + 0x33E54, OTHER_OWNER)
    seal(save, 0x310, 0x100000)
    assert "Owner matches menu: no" in report(make_save(), save)


def test_changed_account() -> None:
    text = report(make_save((0, 100, 0)), make_save((0, 160, 0), owner=OTHER_OWNER))
    assert "Menu owner: changed" in text
    assert "Reading: the slot belongs to a different account" in text


def test_half_written_slot_is_inconclusive() -> None:
    damaged = make_save((0, 160, 0))
    damaged[0x310 + 0x80000] ^= 1
    text = report(make_save((0, 100, 0)), damaged)
    assert "Checksum valid: before yes, after no" in text
    assert "Owner matches menu: before yes, after unknown" in text
    assert "Reading: inconclusive" in text
    for unreliable in ("Play time change", "NG cycle", "Changed player fields", "Flags turned"):
        assert unreliable not in text


@pytest.mark.parametrize("offset", [0x24, 0xD4, 0xD5, 0x108])
@pytest.mark.parametrize("damaged_side", ["before", "after"])
def test_damaged_menu_makes_menu_conclusions_unknown(offset: int, damaged_side: str) -> None:
    saves = {side: make_save((0, 100, 0)) for side in ("before", "after")}
    saves[damaged_side][MENU + offset] ^= 1
    text = report(saves["before"], saves["after"])
    assert "Menu owner: unknown" in text
    assert "Slot occupancy is unknown" in text
    assert "Slot 1: occupancy unknown" in text
    for claim in ("became", "occupied in both", "No occupied slots", "Menu owner: changed"):
        assert claim not in text
    if offset not in (0xD4, 0xD5):
        yes, unknown = ("after", "before") if damaged_side == "before" else ("before", "after")
        for line in text.splitlines():
            if "matches menu" in line:
                assert f"{yes} yes" in line and f"{unknown} unknown" in line


def test_damaged_empty_menu_does_not_claim_no_slots() -> None:
    damaged = make_save()
    damaged[MENU + 0x24] ^= 1
    text = report(damaged, damaged)
    assert "Slot occupancy is unknown" in text
    assert "No occupied slots" not in text


def test_unrecognized_section_layout() -> None:
    changed = make_save((0, 160, 0))
    struct.pack_into("<I", changed, 0x310 + 0x33E34, 7)
    seal(changed, 0x310, 0x100000)
    assert "layout was not recognized" in report(make_save((0, 100, 0)), changed)


def test_command_is_read_only_and_private(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = tmp_path / str(OWNER)
    folder.mkdir()
    paths = [folder / "before.sl2", folder / "after.sl2"]
    contents = [bytes(make_save((0, 100, 0))), bytes(make_save((0, 160, 0), owner=OTHER_OWNER))]
    for path, content in zip(paths, contents, strict=True):
        path.write_bytes(content)
        path.chmod(0o400)
    compare_saves.main([str(path) for path in paths])
    output = "".join(capsys.readouterr())
    for owner in (OWNER, OTHER_OWNER):
        account = owner & 0xFFFFFFFF
        for secret in (str(owner), f"{owner:x}", str(account), f"{account:x}"):
            assert secret not in output.lower()
    assert str(tmp_path) not in output and "before.sl2" not in output
    assert [path.read_bytes() for path in paths] == contents
    assert sorted(folder.iterdir()) == sorted(paths)


@pytest.mark.parametrize("problem", ["missing", "short", "wrong header", "extra argument"])
def test_errors_do_not_reveal_paths(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], problem: str
) -> None:
    path = tmp_path / "private-name.sl2"
    save = make_save()
    if problem == "short":
        path.write_bytes(save[:-1])
    elif problem == "wrong header":
        path.write_bytes(b"XXXX" + save[4:])
    args = [str(path)] * (3 if problem == "extra argument" else 2)
    with pytest.raises(SystemExit) as error:
        compare_saves.main(args)
    captured = capsys.readouterr()
    text = f"{error.value}{captured.out}{captured.err}"
    assert "private-name" not in text and str(tmp_path) not in text


def test_private_values_are_hidden_from_repr() -> None:
    assert str(OWNER) not in repr(compare_saves.parse_save(bytes(make_save((0, 1, 0)))))

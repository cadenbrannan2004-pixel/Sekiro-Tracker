import hashlib
import struct
from pathlib import Path

import pytest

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
        "  Play time change: +60 seconds",
        "  Play time matches menu: before yes, after yes",
        "  NG cycle: 0 -> 1",
        "  Changed player fields: 0xE0, 0x12C, 0x130",
        "  Reading: possible new playthrough",
    ]


def test_occupancy_changes() -> None:
    text = report(make_save((0, 100, 0)), make_save((9, 5, 0)))
    assert "Slot 1: became empty" in text
    assert "Slot 10: became occupied" in text
    assert "No occupied slots" in report(make_save(), make_save())


def test_changed_account() -> None:
    text = report(make_save((0, 100, 0)), make_save((0, 160, 0), owner=OTHER_OWNER))
    assert "Menu owner: changed" in text
    assert "Reading: the slot belongs to a different account" in text


def test_half_written_slot_is_inconclusive() -> None:
    damaged = make_save((0, 160, 0))
    damaged[0x310 + 0x80000] ^= 1
    text = report(make_save((0, 100, 0)), damaged)
    assert "Checksum valid: before yes, after no" in text
    assert "Reading: inconclusive" in text


def test_damaged_menu_is_reported() -> None:
    damaged = make_save((0, 100, 0))
    damaged[MENU + 0x108] ^= 1
    text = report(make_save((0, 100, 0)), damaged)
    assert "Menu checksum valid: before yes, after no" in text
    assert "Play time matches menu: before yes, after no" in text
    assert "Slot occupancy may be wrong" in text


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

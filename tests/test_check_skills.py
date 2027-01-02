import struct
import sys
from pathlib import Path

import pytest
from save_layout import CARRIED, Layout, blank_slot, put_item

from sekiro_tracker.skill_map import SKILLS, get_skills
from tools.check_skills import describe, main

INVENTORY = 0x8F70C
WEAPON = 0x80000000
GOOD = 0xB0000000
POINTS_EARNED = 0x345A8
SKILL_POINTS = 1200
FRAGMENTS = (5500, 5501, 5502)
FINISHED_MASK = 5510
BOSS_REMATCH = 12500
STEAM_ID = "76561197960265729"


def character(*goods: int, earned: int, unspent: int = 0) -> bytes:
    data = blank_slot()
    struct.pack_into("<I", data, POINTS_EARNED, earned)
    for skill in (210000, 410000):
        put_item(data, INVENTORY, WEAPON, skill)
    if unspent:
        put_item(data, INVENTORY, GOOD, SKILL_POINTS, unspent)
    for item in goods:
        put_item(data, INVENTORY, GOOD, item, 1)
    return bytes(data)


def save_file(folder: Path, slot: bytes | None) -> Path:
    data = bytearray(0xA00484 + 10)
    data[:4] = b"BND4"
    if slot:
        data[0x310 : 0x310 + len(slot)] = slot
        data[0xA00484] = 1
    path = folder / STEAM_ID / "S0000.sl2"
    path.parent.mkdir()
    path.write_bytes(data)
    return path


def run(path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["check_skills", str(path)])
    main()


def test_the_list_matches_the_published_totals() -> None:
    totals = {
        tree: (len(skills), sum(cost for _, cost in skills.values()))
        for tree, skills in SKILLS.items()
    }
    assert totals == {
        "Shinobi Arts": (13, 34),
        "Prosthetic Arts": (12, 31),
        "Ashina Arts": (7, 18),
        "Temple Arts": (7, 22),
        "Mushin Arts": (3, 20),
    }


@pytest.mark.parametrize(
    ("goods", "earned", "result"),
    [
        ((), 5, "The points match exactly."),
        ((FINISHED_MASK,), 5, "The points match exactly."),
        ((FINISHED_MASK,), 15, "10 more points were spent. They could be attack upgrades"),
        ((FINISHED_MASK,), 16, "11 more points were spent, and they are unexplained."),
        ((), 15, "10 more points were spent, and they are unexplained."),
        (FRAGMENTS, 15, "10 more points were spent, and they are unexplained."),
        ((BOSS_REMATCH,), 15, "10 more points were spent, and they are unexplained."),
        ((FINISHED_MASK,), 0, "The skills cost 5 more than was spent, and that is unexplained."),
    ],
)
def test_points_are_compared_with_the_skills(
    goods: tuple[int, ...], earned: int, result: str
) -> None:
    report = describe(character(*goods, earned=earned, unspent=2))
    assert result in report
    assert "-" not in report.splitlines()[1]
    assert ("could be" in report) is ("could be" in result)


@pytest.mark.parametrize("layout", ["old", "new"])
def test_learned_skills_are_read_in_both_layouts(layout: Layout) -> None:
    data = blank_slot(layout)
    put_item(data, CARRIED[layout], WEAPON, 410000)
    trees = {tree["name"]: tree["skills"] for tree in get_skills(bytes(data))}
    assert sum(skill["collected"] for skills in trees.values() for skill in skills) == 1
    assert trees["Ashina Arts"][0] == {"name": "Ichimonji", "points": 2, "collected": True}


def test_unreadable_skills_are_unknown_and_not_missing() -> None:
    skills = [skill for tree in get_skills(bytes(0x100000)) for skill in tree["skills"]]
    assert len(skills) == 42
    assert all(skill["collected"] is None for skill in skills)


def test_an_unreadable_slot_says_so() -> None:
    assert describe(bytes(0x100000)) == "The skills in this slot can't be read."


def test_a_save_is_described_without_its_location(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    run(save_file(tmp_path, character(earned=5, unspent=2)), monkeypatch)
    output = "".join(capsys.readouterr())
    assert "Slot 1\n2 unspent, 5 earned, 3 spent on skills\nThe points match exactly.\n" in output
    assert "Shinobi Arts: 1 of 13\n  Learned: Whirlwind Slash\n" in output
    assert "Mushin Arts: 0 of 3\n  Learned: none" in output
    assert STEAM_ID not in output and str(tmp_path) not in output


@pytest.mark.parametrize("problem", ["missing", "folder", "cut short", "empty", "no characters"])
def test_a_bad_save_gives_one_sentence_without_its_location(
    problem: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = save_file(tmp_path, None)
    if problem == "missing":
        path.unlink()
    elif problem == "folder":
        path = path.parent
    elif problem in ("cut short", "empty"):
        path.write_bytes(b"BND4" if problem == "cut short" else b"")
    with pytest.raises(SystemExit) as stopped:
        run(path, monkeypatch)
    expected = {
        "missing": "That save is missing or can't be opened.",
        "folder": "That save is missing or can't be opened.",
        "no characters": "That save has no characters.",
    }.get(problem, "That file isn't a complete Sekiro save.")
    assert stopped.value.code == expected
    assert "".join(capsys.readouterr()) == ""

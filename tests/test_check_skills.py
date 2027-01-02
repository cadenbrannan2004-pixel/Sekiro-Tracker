import struct

import pytest
from save_layout import CARRIED, GOOD, WEAPON, Layout, blank_slot, put_item

from sekiro_tracker.skill_map import SKILLS, get_skills
from tools.check_skills import POINTS_EARNED_OFFSET, describe


def learned(*skills: int, earned: int, unspent: int = 0, mask: bool = False) -> str:
    data = blank_slot()
    struct.pack_into("<I", data, POINTS_EARNED_OFFSET, earned)
    for skill in skills:
        put_item(data, CARRIED["new"], WEAPON, skill)
    for item, amount in ((1200, unspent), (12500, 3 if mask else 0)):
        if amount:
            put_item(data, CARRIED["new"], GOOD, item, amount)
    return describe(bytes(data))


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
    ("save", "fits"),
    [
        ({"earned": 5, "unspent": 2}, True),
        ({"earned": 15, "unspent": 2, "mask": True}, True),
        ({"earned": 15, "unspent": 2}, False),
        ({"earned": 16, "unspent": 2, "mask": True}, False),
        ({"earned": 4, "unspent": 2}, False),
    ],
)
def test_points_are_checked_against_the_skills(save: dict, fits: bool) -> None:
    report = learned(210000, 410000, **save)
    assert ("The points add up." in report) is fits
    assert "Shinobi Arts: 1 of 13\n  Learned: Whirlwind Slash\n" in report
    assert "Mushin Arts: 0 of 3\n  Learned: none" in report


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

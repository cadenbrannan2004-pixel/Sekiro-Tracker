import struct
from typing import Literal

import pytest
from save_layout import CARRIED, GOOD, blank_slot, put_item

from sekiro_tracker.stats_reader import PLAY_TIME_OFFSET, SOULS_OFFSET, read_stats

LAYOUTS: list[Literal["old", "new"]] = ["old", "new"]


@pytest.mark.parametrize("layout", LAYOUTS)
def test_this_run_numbers_are_read_from_both_layouts(layout: Literal["old", "new"]) -> None:
    data = blank_slot(layout)
    struct.pack_into("<I", data, PLAY_TIME_OFFSET, 50_700)
    struct.pack_into("<I", data, SOULS_OFFSET, 1234)
    struct.pack_into("<I", data, 0x345B4, 405)
    put_item(data, CARRIED[layout], GOOD, 1200, 3)
    stats = read_stats(bytes(data))
    assert (stats["play_time"], stats["sen"], stats["skill_points"]) == (50_700, 1234, 3)


def test_no_skill_points_left_is_zero() -> None:
    assert read_stats(bytes(blank_slot()))["skill_points"] == 0


def test_numbers_that_cannot_be_read_are_never_zero() -> None:
    data = blank_slot()
    data[0x33F8C:0x33F98] = bytes(12)
    assert read_stats(bytes(data))["skill_points"] is None
    short = read_stats(bytes(0x1000))
    assert short["skill_points"] is None
    assert "sen" not in short and "play_time" not in short

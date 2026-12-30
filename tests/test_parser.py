import pytest

from sekiro_tracker.achievements import build_report
from sekiro_tracker.event_flags import read_flag
from sekiro_tracker.save_reader import extract_slot, find_active_slots


def test_summary_takes_precedence_over_leftover_bytes(synthetic_save: bytes) -> None:
    assert find_active_slots(synthetic_save) == [1]
    slot = extract_slot(synthetic_save, 1)
    assert len(slot) == 0x100000
    assert read_flag(slot, 6000) is True
    assert read_flag(slot, 6001) is False
    assert read_flag(slot, 6031) is True
    assert read_flag(slot, 6032) is True
    assert read_flag(slot, 8000) is None


@pytest.mark.parametrize("index", [-1, 10])
def test_invalid_slot(index: int) -> None:
    with pytest.raises(ValueError):
        extract_slot(b"", index)


def test_incomplete_save_is_rejected(synthetic_save: bytes) -> None:
    for data in (b"", synthetic_save[:-1], bytes(len(synthetic_save))):
        with pytest.raises(ValueError, match="incomplete"):
            find_active_slots(data)


def test_complete_save_can_have_no_characters(synthetic_save: bytes) -> None:
    assert find_active_slots(synthetic_save[:-10] + bytes(10)) == []


def test_empty_slot_report() -> None:
    report = build_report(bytes(0x100000))
    for key, count in (("prayer_beads", 40), ("gourd_seeds", 9)):
        assert len(report[key]) == count
        assert all(row["collected"] is False for row in report[key])

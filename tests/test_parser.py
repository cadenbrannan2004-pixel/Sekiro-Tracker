import pytest

from sekiro_tracker.achievements import build_report
from sekiro_tracker.event_flags import read_flag
from sekiro_tracker.save_reader import extract_slot, find_active_slots


@pytest.fixture
def synthetic_save() -> bytes:
    # Use fixed layout positions so a change to parser offsets breaks this fixture.
    data = bytearray(0xA00484 + 10)
    data[0xA00484 + 1] = 1
    data[0x310] = 1  # deleted slot still has data
    start = 0x310 + 0x100010
    data[start + 0x334 : start + 0x33C] = bytes.fromhex("01000080 00000080")
    return bytes(data)


def test_summary_takes_precedence_over_leftover_bytes(synthetic_save: bytes) -> None:
    assert find_active_slots(synthetic_save) == [1]
    slot = extract_slot(synthetic_save, 1)
    assert len(slot) == 0x100000
    assert read_flag(slot, 6000) is True
    assert read_flag(slot, 6001) is False
    assert read_flag(slot, 6031) is True
    assert read_flag(slot, 6032) is True
    assert read_flag(slot, 9000) is None


@pytest.mark.parametrize("index", [-1, 10])
def test_invalid_slot(index: int) -> None:
    with pytest.raises(ValueError):
        extract_slot(b"", index)


def test_empty_slot_report() -> None:
    report = build_report(bytes(0x100000))
    for key, count in (("prayer_beads", 40), ("gourd_seeds", 9)):
        assert len(report[key]) == count
        assert all(row["collected"] is False for row in report[key])

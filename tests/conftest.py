import pytest


@pytest.fixture
def synthetic_save() -> bytes:
    data = bytearray(0xA00484 + 10)
    data[0] = 1
    data[0xA00484 + 1] = 1
    data[0x310] = 1
    start = 0x310 + 0x100010
    data[start + 0x334 : start + 0x33C] = bytes.fromhex("01000080 00000080")
    return bytes(data)

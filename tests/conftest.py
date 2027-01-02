import pytest
from flask.testing import FlaskClient

from sekiro_tracker import server
from sekiro_tracker.save_reader import SLOT_STRIDE


class TrackerPage(FlaskClient):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.environ_base |= {
            "HTTP_ORIGIN": "http://localhost",
            "HTTP_X_TRACKER_TOKEN": server.TOKEN,
        }


server.app.test_client_class = TrackerPage


@pytest.fixture
def synthetic_save() -> bytes:
    data = bytearray(0xA00484 + 10)
    data[:4] = b"BND4"
    data[0x48:0x50] = SLOT_STRIDE.to_bytes(8, "little")
    data[0xA00484 + 1] = 1
    data[0x310] = 1
    start = 0x310 + 0x100010
    data[start + 0x334 : start + 0x33C] = bytes.fromhex("01000080 00000080")
    return bytes(data)

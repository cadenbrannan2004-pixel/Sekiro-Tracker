from dataclasses import dataclass

from .inventory_reader import get_good_quantity


@dataclass
class QuantityTarget:
    name: str
    item_id: int
    checkbox: bool = False
    video: str = ""
    group: str = ""
    context: str = ""
    needed: int = 0


QUANTITY_TARGETS: list[QuantityTarget] = [
    QuantityTarget("Lapis Lazuli", 6400, context="All the tool upgrades need 10 on one character, and one run has at most 6.", needed=10),
    QuantityTarget("Treasure Carp Scale", 10000, context="No achievement needs all 42."),
    QuantityTarget("Shinobi Esoteric Text", 2920, checkbox=True, video="https://youtu.be/aH-lHErhCjI?si=I6hQ8qhasIwkqHmt&t=40"),
    QuantityTarget("Prosthetic Esoteric Text", 2921, checkbox=True, video="https://youtu.be/aH-lHErhCjI?si=JrDBnPV5fDf3dYLA&t=69"),
    QuantityTarget("Ashina Esoteric Text", 2922, checkbox=True, video="https://youtu.be/aH-lHErhCjI?si=OYdEv5QA1tCos6dK&t=98"),
    QuantityTarget("Senpou Esoteric Text", 2923, checkbox=True, video="https://youtu.be/aH-lHErhCjI?si=3aZ83BOyqgvd2OcA&t=199"),
    QuantityTarget("Mushin Esoteric Text", 2924, checkbox=True, video="https://youtu.be/aH-lHErhCjI?si=xXiXrjFBS-XOPr_P&t=248"),
    QuantityTarget("Bloodsmoke Ninjutsu", 2100, checkbox=True, group="ninjutsu", video=""),
    QuantityTarget("Puppeteer Ninjutsu", 2110, checkbox=True, group="ninjutsu", video=""),
    QuantityTarget("Bestowal Ninjutsu", 2120, checkbox=True, group="ninjutsu", video=""),
]


def get_quantity_state(slot_data: bytes) -> dict[str, dict]:
    result = {}
    for item in QUANTITY_TARGETS:
        have = get_good_quantity(slot_data, item.item_id)
        result[item.name] = {
            "id": item.item_id,
            "have": have,
            "checkbox": item.checkbox,
            "video": item.video,
            "group": item.group,
        }
        if item.checkbox:
            result[item.name]["complete"] = None if have is None else have >= 1
        else:
            result[item.name]["context"] = item.context
            result[item.name]["needed"] = item.needed
    return result

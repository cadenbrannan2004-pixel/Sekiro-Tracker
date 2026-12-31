from dataclasses import dataclass

from .boss_map import REQUIRED_BOSSES
from .event_flags import read_flag


@dataclass(frozen=True)
class Idol:
    name: str
    flag: int
    needs: str = ""


@dataclass(frozen=True)
class Area:
    id: str
    name: str
    idols: tuple[Idol, ...]
    needs: str = ""
    note: str = ""


AREAS = [
    Area(
        "outskirts",
        "Ashina Outskirts",
        (
            Idol("Dilapidated Temple", 11100000),
            Idol("Ashina Outskirts", 11100006),
            Idol("Outskirts Wall - Gate Path", 11100001),
            Idol("Outskirts Wall - Stairway", 11100002),
            Idol("Underbridge Valley", 11100003),
            Idol("Ashina Castle Gate Fortress", 11100004),
            Idol("Ashina Castle Gate", 11100005),
            Idol("Flames of Hatred", 11100007, "divine_dragon"),
        ),
    ),
    Area(
        "hirata",
        "Hirata Estate",
        (
            Idol("Dragonspring - Hirata Estate", 11000000),
            Idol("Estate Path", 11000001),
            Idol("Bamboo Thicket Slope", 11000002),
            Idol("Hirata Estate - Main Hall", 11000003),
            Idol("Hirata Audience Chamber", 11000005),
            Idol("Hirata Estate - Hidden Temple", 11000004),
        ),
    ),
    Area(
        "castle",
        "Ashina Castle",
        (
            Idol("Ashina Castle", 11110000),
            Idol("Upper Tower - Antechamber", 11110001),
            Idol("Upper Tower - Ashina Dojo", 11110007),
            Idol("Castle Tower Lookout", 11110002),
            Idol("Upper Tower - Kuro's Room", 11110003),
            Idol("Old Grave", 11110006),
            Idol("Great Serpent Shrine", 11110004),
            Idol("Abandoned Dungeon Entrance", 11110005),
            Idol("Ashina Reservoir", 11120001),
            Idol("Near Secret Passage", 11120000, "divine_dragon"),
        ),
        note="When the castle is invaded, every idol here stops working except Abandoned Dungeon Entrance. "
        "Travel there, walk back in, and touch each one again. One guide says you have to beat the bosses there first. "
        "Guides only reach Near Secret Passage after the Divine Dragon, but we haven't checked that in the game.",
    ),
    Area(
        "dungeon",
        "Abandoned Dungeon",
        (
            Idol("Underground Waterway", 11300000),
            Idol("Bottomless Hole", 11300001),
        ),
    ),
    Area(
        "senpou",
        "Senpou Temple, Mt. Kongo",
        (
            Idol("Senpou Temple, Mt. Kongo", 12000000),
            Idol("Shugendo", 12000001),
            Idol("Temple Grounds", 12000002),
            Idol("Main Hall", 12000003),
            Idol("Inner Sanctum", 12000004),
            Idol("Sunken Valley Cavern", 12000005),
            Idol("Bell Demon's Temple", 12000006),
        ),
    ),
    Area(
        "valley",
        "Sunken Valley",
        (
            Idol("Under-Shrine Valley", 11700007),
            Idol("Sunken Valley", 11700000),
            Idol("Gun Fort", 11700001),
            Idol("Riven Cave", 11700002),
            Idol("Bodhisattva Valley", 11700008),
            Idol("Guardian Ape's Watering Hole", 11700003),
        ),
    ),
    Area(
        "depths",
        "Ashina Depths",
        (
            Idol("Ashina Depths", 11700005),
            Idol("Poison Pool", 11700004),
            Idol("Guardian Ape's Burrow", 11700006),
            Idol("Hidden Forest", 11500000),
            Idol("Mibu Village", 11500001),
            Idol("Water Mill", 11500002),
            Idol("Wedding Cave Door", 11500003),
        ),
    ),
    Area(
        "fountainhead",
        "Fountainhead Palace",
        (
            Idol("Fountainhead Palace", 12500000),
            Idol("Vermilion Bridge", 12500001),
            Idol("Mibu Manor", 12500006),
            Idol("Flower Viewing Stage", 12500002),
            Idol("Great Sakura", 12500003),
            Idol("Palace Grounds", 12500004),
            Idol("Feeding Grounds", 12500007),
            Idol("Near Pot Noble", 12500008),
            Idol("Sanctuary", 12500005),
        ),
        needs="great_shinobi_owl",
        note="To get here, bring Kuro his items, let Emma help you with the incense, "
        "then pray in the Wedding Cave in Ashina Depths.",
    ),
]
BOSS_NAMES = {boss.id: boss.name for boss in REQUIRED_BOSSES}
STATUS_FROM_BOSS = {
    "beaten": "not_found",
    "choice": "choice",
    "closed": "closed",
    "unknown": "unknown",
}


def place_status(lit: bool | None, needs: str, bosses: dict[str, str]) -> str:
    if lit:
        return "found"
    if lit is None:
        return "unknown"
    return STATUS_FROM_BOSS.get(bosses[needs], "later") if needs else "not_found"


def boss_statuses(playthrough: dict) -> dict[str, str]:
    route_known = playthrough["route"] is not None
    return {row["id"]: row["status"] if route_known else "unknown" for row in playthrough["bosses"]}


def _area_status(statuses: list[str]) -> str:
    if "found" in statuses:
        return "found"
    if "unknown" in statuses:
        return "unknown"
    for status in ("closed", "choice"):
        if set(statuses) == {status}:
            return status
    return "not_found"


def get_areas(slot_data: bytes, playthrough: dict) -> list[dict]:
    bosses = boss_statuses(playthrough)
    rows = []
    for area in AREAS:
        lit = [read_flag(slot_data, idol.flag) for idol in area.idols]
        needs = area.needs
        contradiction = any(lit) and needs and bosses[needs] in ("closed", "choice")
        idols = []
        for idol, value in zip(area.idols, lit, strict=True):
            required = idol.needs or needs
            status = place_status(value, required, bosses)
            if contradiction and status != "found":
                status = "unknown"
            after = BOSS_NAMES[required] if status == "later" else ""
            idols.append({"id": idol.flag, "name": idol.name, "status": status, "after": after})
        rows.append(
            {
                "id": area.id,
                "name": area.name,
                "note": area.note,
                "status": _area_status([idol["status"] for idol in idols]),
                "found": sum(value is True for value in lit),
                "idols": sorted(idols, key=lambda idol: idol["status"] == "found"),
            }
        )
    return rows

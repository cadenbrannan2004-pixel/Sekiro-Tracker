
from dataclasses import asdict, dataclass

from .bead_map import SECOND_VISIT
from .event_flags import read_flag
from .inventory_reader import get_good_quantity
from .route_warnings import BOSS_NEEDS_OWL, BOSS_NEEDS_REFUSAL, OWL_FATHER, RouteWarning


@dataclass
class Boss:
    id: str
    name: str
    region: str
    flag: int = 0
    items: tuple[int, ...] = ()
    achievement: str = ""
    note: str = ""
    tip: str = ""
    warning: RouteWarning | None = None


# fmt: off
REQUIRED_BOSSES: list[Boss] = [
    Boss("gyoubu", "Gyoubu Masataka Oniwa", "Ashina Outskirts", flag=9301, achievement="Gyoubu Masataka Oniwa"),
    Boss("lady_butterfly", "Lady Butterfly", "Hirata Estate", flag=9302, achievement="The Phantom Lady Butterfly"),
    Boss("genichiro", "Genichiro Ashina", "Ashina Castle", flag=9303, achievement="Genichiro Ashina"),
    Boss("folding_screen_monkeys", "Folding Screen Monkeys", "Senpou Temple", flag=9305, achievement="Folding Screen Monkeys"),
    Boss("guardian_ape", "Guardian Ape", "Sunken Valley", flag=9304, achievement="Guardian Ape"),
    Boss("corrupted_monk_ghost", "Corrupted Monk", "Ashina Depths", flag=9306, items=(5205, 5305)),
    Boss("headless_ape", "Headless Ape", "Ashina Depths", flag=9307, items=(5213, 5313)),
    Boss("great_shinobi_owl", "Great Shinobi Owl", "Ashina Castle", flag=9308, achievement="Great Shinobi - Owl", warning=BOSS_NEEDS_REFUSAL),
    Boss("owl_father", "Owl (Father)", SECOND_VISIT, flag=9317, achievement="Father Surpassed", note="Needs the Father's Bell Charm from Emma", warning=OWL_FATHER),
    Boss("true_corrupted_monk", "True Corrupted Monk", "Fountainhead Palace", flag=9309, achievement="Corrupted Monk", warning=BOSS_NEEDS_REFUSAL),
    Boss("divine_dragon", "Divine Dragon", "Fountainhead Palace", flag=9310, achievement="Gracious Gift of Tears", warning=BOSS_NEEDS_REFUSAL),
    Boss("demon_of_hatred", "Demon of Hatred", "Ashina Outskirts", flag=9313, achievement="Demon of Hatred", warning=BOSS_NEEDS_REFUSAL),
    Boss("isshin_sword_saint", "Isshin, the Sword Saint", "Ashina Reservoir", flag=9312, achievement="Sword Saint, Isshin Ashina", warning=BOSS_NEEDS_REFUSAL),
    Boss("emma", "Emma, the Gentle Blade", "Ashina Castle", flag=9315, items=(5212, 5312), warning=BOSS_NEEDS_OWL),
    Boss("isshin_ashina", "Isshin Ashina", "Ashina Castle", flag=9316, achievement="Isshin Ashina", warning=BOSS_NEEDS_OWL),
]

HIDDEN_BOSSES: list[Boss] = [
    Boss("great_serpent", "Great Serpent", "Sunken Valley", achievement="Great Serpent",
         note="Needs Puppeteer Ninjutsu",
         tip="Use Puppeteer Ninjutsu on the rat by the kite at Senpou Temple, ride the kite across, then drop onto the serpent past the Sunken Valley Cavern idol. The other snake, the one guarding a shrine, can't be killed. One guide says the serpent isn't there until it has attacked you in Sunken Valley"),
    Boss("great_colored_carp", "Great Colored Carp", "Fountainhead Palace", achievement="Great Colored Carp",
         note="Needs Truly Precious Bait",
         tip="Spend scales with a Pot Noble until he gives you Truly Precious Bait, then ring the bell at the Feeding Grounds and feed it to the carp. Then go to the Guardian Ape's Watering Hole and pick up the whisker by its body. That should give you the achievement", warning=BOSS_NEEDS_REFUSAL),
    Boss("guardian_ape_severed", "Guardian Ape (Mortal Blade)", "Ashina Depths", achievement="Guardian Ape Immortality Severed",
         note="Needs the Mortal Blade",
         tip="Beat the ape a second time in Ashina Depths, then walk up to the body and use the Mortal Blade. If you don't have the Blade yet, come back with it"),
]
# fmt: on

MAN_WITHOUT_EQUAL = "Man Without Equal"


def get_boss_kills(slot_data: bytes) -> dict[str, bool | None]:
    kills = {}
    for boss in REQUIRED_BOSSES:
        if boss.items:
            beaten = read_flag(slot_data, boss.flag)
            if beaten is False:
                held = [get_good_quantity(slot_data, item) for item in boss.items]
                beaten = None if None in held else any(held)
            kills[boss.id] = beaten
    return kills


def _beaten_by_any(boss_id: str, kills: list[dict[str, bool | None]]) -> bool | None:
    results = [character.get(boss_id) for character in kills]
    if True in results:
        return True
    return None if not results or None in results else False


def _rows(
    bosses: list[Boss],
    achievements: dict[str, bool | None] | None,
    kills: list[dict[str, bool | None]],
) -> list[dict]:
    rows = []
    for boss in bosses:
        if not boss.achievement:
            defeated = _beaten_by_any(boss.id, kills)
        else:
            defeated = None if achievements is None else achievements.get(boss.achievement)
        rows.append({
            "id": boss.id,
            "name": boss.name,
            "region": boss.region,
            "achievement": boss.achievement,
            "note": boss.note,
            "tip": boss.tip,
            "warning": asdict(boss.warning) if boss.warning else None,
            "defeated": defeated,
        })
    return rows


def get_account_bosses(
    achievements: dict[str, bool | None] | None, kills: list[dict[str, bool | None]]
) -> dict:
    return {
        "steam_available": achievements is not None,
        "man_without_equal": None if achievements is None else achievements.get(MAN_WITHOUT_EQUAL),
        "required": _rows(REQUIRED_BOSSES, achievements, kills),
        "hidden": _rows(HIDDEN_BOSSES, achievements, kills),
    }


_ids = [boss.id for boss in REQUIRED_BOSSES + HIDDEN_BOSSES]
if len(_ids) != len(set(_ids)):
    raise ValueError("Duplicate boss id")
del _ids

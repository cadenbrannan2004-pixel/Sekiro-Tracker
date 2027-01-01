from dataclasses import dataclass

from .event_flags import read_flag
from .idol_map import BOSS_NAMES, boss_statuses, place_status
from .inventory_reader import owned_weapon_ids
from .stats_reader import NG_PLUS_OFFSET

OWL = "great_shinobi_owl"
NOBLE_REWARD = "Use a Pot Noble's Truly Precious Bait, then check where his pot was"
CARP_NOTE = "A carp counts once it's killed, so remember to pick up its scale."
DIVE_NOTE = "You can't dive until you beat the Corrupted Monk in Ashina Depths."
ATTENDANT_NOTE = "Get both attendant rewards before you poison the Great Carp. Guides don't agree on whether you can still get them afterwards."
SHOP_NOTE = "What you bought may include an earlier run, because we haven't confirmed that shops start over in New Game+."
REWARD_NOTE = "The reward for Koremori's bait may not count here, because it hasn't been seen in a save yet."


@dataclass(frozen=True)
class Place:
    name: str
    total: int
    flags: dict[int, int]
    needs: str = ""
    shop: bool = False
    hint: str = ""
    dive: bool = False


def _place(name: str, *flags: int, each: int = 1, needs: str = "", hint: str = "", dive: bool = False) -> Place:
    return Place(name, each * len(flags), dict.fromkeys(flags, each), needs, hint=hint, dive=dive)


def _shop(name: str, flag: int, needs: str = "") -> Place:
    return Place(name, 2, {flag: 1, flag + 1: 2}, needs, shop=True)


ATTENDANT = (
    _place("Feed the Great Carp Precious Bait for its attendant, first time", 50006250, needs=OWL),
    _place("Feed the Great Carp Precious Bait for its attendant, second time", 50006251, each=3, needs=OWL),
)
SCALES = {
    "Hirata Estate": [
        _place("On the shore near the first bridge", 51000280),
        _place("Carp near the first bridge", 11000450),
        _place("Carp near Pot Noble Harunaga", 11000451),
        _place("Carp under the bamboo slope bridge", 11000452),
        _place("Deep carp under the bamboo slope bridge", 11000453, dive=True),
        _place("Deep carp in the first lake", 11000459, 11000460, dive=True),
    ],
    "Ashina Castle": [
        _place("Bottom of the moat", 51110460, dive=True),
        _place("Deep carp in the moat", 11110652, dive=True),
    ],
    "Senpou Temple, Mt. Kongo": [
        _place("Carp in the temple pond", 12000690, 12000691),
    ],
    "Sunken Valley": [
        _place("Bottom of the lake before Riven Cave", 51700920, dive=True),
        _place("Deep carp in the lake before Riven Cave", 11700450, 11700451, dive=True),
    ],
    "Ashina Depths": [
        _place("Down the river from Mibu Village", 51500230),
        _place("Deep carp up the river from Water Mill", 11500562, dive=True),
        _shop("Buy from the Exiled Memorial Mob, 500 sen each", 71501070),
        _place("Give the Head Priest Water of the Palace, reload, then kill him", 50006281, each=5, needs=OWL,
               hint="The water is in the chest in Mibu Manor's hidden room."),
    ],
    "Fountainhead Palace": [
        _place("Hidden room below Mibu Manor", 52500100, 52500120, 52500570, needs=OWL, dive=True,
               hint="Dive through the puddle before the Flower Viewing Stage."),
        *ATTENDANT,
        _place("Sunken house in the lake", 52500440, 52500450, 52500460, needs=OWL, dive=True),
        _place("Giant skeleton in the lake", 52500480, 52500490, needs=OWL, dive=True),
        _place("Lake carp near Vermilion Bridge", 12500610, needs=OWL),
        _place("Lake carp farther out from Vermilion Bridge", 12500611, needs=OWL),
        _place("Lake carp under the Feeding Grounds", 12500612, needs=OWL),
        _place("Lake carp near the sunken house", 12500621, needs=OWL),
        _place("Lake carp near the first nobles' house", 12500622, needs=OWL),
        _place("Lake carp under the Great Sakura's branch", 12500623, needs=OWL),
        _place("Lake carp in the middle of the lake", 12500627, needs=OWL),
    ],
}
LAPIS_LAZULI = {
    "Fountainhead Palace": [
        _place("Defeat the Shichimen Warrior under the waterfall behind the Flower Viewing Stage", 52500930, needs=OWL),
    ],
    "Hirata Estate or Fountainhead Palace": [
        _shop("Buy from a Pot Noble, 6 scales each", 72501020, needs=OWL),
        Place(NOBLE_REWARD, 1, {50006361: 1, 50006366: 1}, OWL),
    ],
    "Ashina Outskirts": [
        _place("Defeat the Demon of Hatred", 50002040, each=2, needs="divine_dragon"),
    ],
}
MATERIALS = {"Lapis Lazuli": LAPIS_LAZULI, "Treasure Carp Scale": SCALES}
SCALE_PRICES = {
    71001000: 5,
    71001010: 2,
    71001020: 7,
    71001040: 1,
    72501000: 12,
    72501020: 6,
    72501021: 12,
    72501030: 1,
}
LAPIS_UPGRADES = {70500: 2, 72300: 3, 73300: 3, 75300: 2}


def _collected(slot_data: bytes, place: Place) -> int | None:
    lit = {flag: read_flag(slot_data, flag) for flag in place.flags}
    if None in lit.values():
        return None
    return min(place.total, sum(amount for flag, amount in place.flags.items() if lit[flag]))


def _describe(place: Place, found: int | None, bosses: dict[str, str]) -> dict:
    status = place_status(None if found is None else found == place.total, place.needs, bosses)
    return {
        "id": str(min(place.flags)),
        "name": place.name,
        "hint": place.hint,
        "dive": place.dive,
        "found": found,
        "total": place.total,
        "status": status,
        "after": BOSS_NAMES[place.needs] if status == "later" else "",
    }


def get_material_places() -> dict[str, list[dict]]:
    return {
        material: [
            {
                "name": area,
                "places": [
                    {"name": p.name, "hint": p.hint, "dive": p.dive, "total": p.total} for p in places
                ],
            }
            for area, places in areas.items()
        ]
        for material, areas in MATERIALS.items()
    }


def get_material_runs(slot_data: bytes, playthrough: dict) -> dict[str, dict]:
    bosses = boss_statuses(playthrough)
    places = [place for areas in MATERIALS.values() for rows in areas.values() for place in rows]
    found = {place.name: _collected(slot_data, place) for place in places}
    if any(
        found[place.name] and not place.shop and bosses.get(place.needs) in ("closed", "choice")
        for place in places
    ):
        bosses = dict.fromkeys(bosses, "unknown")
    later_run = any(slot_data[NG_PLUS_OFFSET : NG_PLUS_OFFSET + 1])
    result = {}
    for material, areas in MATERIALS.items():
        rows = [place for area in areas.values() for place in area]
        counts = [found[place.name] for place in rows]
        notes = []
        if areas is SCALES:
            left = [place for place in rows if found[place.name] != place.total]
            notes.append(CARP_NOTE)
            if any(place.dive for place in left):
                notes.append(DIVE_NOTE)
            if bosses[OWL] != "closed" and any(place in left for place in ATTENDANT):
                notes.append(ATTENDANT_NOTE)
        if areas is LAPIS_LAZULI and found[NOBLE_REWARD] == 0 and bosses[OWL] != "closed":
            notes.append(REWARD_NOTE)
        if later_run and any(found[place.name] for place in rows if place.shop):
            notes.append(SHOP_NOTE)
        result[material] = {
            "found": None if None in counts else sum(counts),
            "total": sum(place.total for place in rows),
            "notes": notes,
            "areas": [
                {
                    "name": area,
                    "places": sorted(
                        (_describe(place, found[place.name], bosses) for place in rows),
                        key=lambda row: row["status"] == "found",
                    ),
                }
                for area, rows in areas.items()
            ],
        }
    return result


def _spent(slot_data: bytes, material: str) -> int | None:
    if material == "Lapis Lazuli":
        owned = owned_weapon_ids(slot_data)
        return None if owned is None else sum(LAPIS_UPGRADES[i] for i in owned & LAPIS_UPGRADES.keys())
    bought = {flag: read_flag(slot_data, flag) for flag in SCALE_PRICES}
    if None in bought.values():
        return None
    return sum(price for flag, price in SCALE_PRICES.items() if bought[flag])


def get_collected(slot_data: bytes, material: str, found: int | None, held: int | None) -> dict:
    spent = _spent(slot_data, material)
    kept = None if held is None or spent is None else held + spent
    first_run = slot_data[NG_PLUS_OFFSET : NG_PLUS_OFFSET + 1] == b"\0"
    return {
        "amount": max((n for n in (found, kept) if n is not None), default=None),
        "at_least": not first_run or found is None or kept is None or kept > found,
        "readable": found is not None and kept is not None,
    }

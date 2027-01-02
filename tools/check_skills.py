import sys
from pathlib import Path

from sekiro_tracker.app_settings import save_path
from sekiro_tracker.inventory_reader import get_good_quantity, owned_weapon_ids
from sekiro_tracker.save_reader import extract_slot, find_active_slots, read_save_file

POINTS_EARNED_OFFSET = 0x345A8
SKILL_POINT_ITEM = 1200
DANCING_DRAGON_MASK_ITEM = 5510
ATTACK_UPGRADE_COST = 5

SKILLS = {
    "Shinobi Arts": {
        210000: ("Whirlwind Slash", 1),
        200100: ("Mid-air Deflection", 1),
        650000: ("A Shinobi's Karma: Body", 2),
        200500: ("Mid-air Combat Arts", 3),
        650100: ("A Shinobi's Karma: Mind", 3),
        660000: ("Breath of Life: Light", 5),
        200300: ("Mikiri Counter", 2),
        200400: ("Run and Slide", 1),
        620000: ("Suppress Presence", 2),
        660400: ("Shinobi Eyes", 3),
        620100: ("Suppress Sound", 3),
        200600: ("Vault Over", 2),
        211000: ("Shadowrush", 6),
    },
    "Prosthetic Arts": {
        301000: ("Chasing Slice", 1),
        301100: ("Fang and Blade", 2),
        200200: ("Mid-air Prosthetic Tool", 3),
        650200: ("Sculptor's Karma: Blood", 2),
        650300: ("Sculptor's Karma: Scars", 3),
        301200: ("Projected Force", 1),
        200000: ("Grappling Hook Attack", 1),
        310000: ("Nightjar Slash", 2),
        640000: ("Emma's Medicine: Potency", 4),
        310100: ("Nightjar Slash Reversal", 3),
        640100: ("Emma's Medicine: Aroma", 5),
        301300: ("Living Force", 4),
    },
    "Ashina Arts": {
        410000: ("Ichimonji", 2),
        660600: ("Ascending Carp", 2),
        660700: ("Descending Carp", 1),
        660200: ("Breath of Nature: Light", 2),
        660800: ("Flowing Water", 3),
        410100: ("Ichimonji: Double", 3),
        411000: ("Ashina Cross", 5),
    },
    "Temple Arts": {
        510000: ("Praying Strikes", 2),
        630000: ("Virtuous Deed", 3),
        510100: ("Praying Strikes - Exorcism", 3),
        630100: ("Most Virtuous Deed", 4),
        511000: ("Senpou Leaping Kicks", 3),
        660500: ("Devotion", 3),
        511100: ("High Monk", 4),
    },
    "Mushin Arts": {
        610100: ("Shadowfall", 6),
        611100: ("Spiral Cloud Passage", 9),
        612100: ("Empowered Mortal Draw", 5),
    },
}


def compare(extra: int, has_mask: bool) -> str:
    if extra == 0:
        return "The points match exactly."
    if extra < 0:
        return f"The points don't match. The skills cost {-extra} more than was spent, and that is unexplained."
    if has_mask and extra % ATTACK_UPGRADE_COST == 0:
        return f"{extra} more points were spent. They could be attack upgrades from the Dancing Dragon Mask."
    return f"The points don't match. {extra} more points were spent, and they are unexplained."


def describe(slot_data: bytes) -> str:
    owned = owned_weapon_ids(slot_data)
    unspent = get_good_quantity(slot_data, SKILL_POINT_ITEM)
    if owned is None or unspent is None:
        return "The skills in this slot can't be read."
    earned = int.from_bytes(slot_data[POINTS_EARNED_OFFSET : POINTS_EARNED_OFFSET + 4], "little")
    cost = sum(points for tree in SKILLS.values() for i, (_, points) in tree.items() if i in owned)
    lines = [
        f"{unspent} unspent, {earned} earned, {cost} spent on skills",
        compare(earned - unspent - cost, bool(get_good_quantity(slot_data, DANCING_DRAGON_MASK_ITEM))),
    ]
    for tree, skills in SKILLS.items():
        known = [name for i, (name, _) in skills.items() if i in owned]
        missing = [name for i, (name, _) in skills.items() if i not in owned]
        lines.append(f"{tree}: {len(known)} of {len(skills)}")
        lines.append(f"  Learned: {', '.join(known) or 'none'}")
        lines.append(f"  Missing: {', '.join(missing) or 'none'}")
    return "\n".join(lines)


def main() -> None:
    try:
        path = Path(sys.argv[1]) if len(sys.argv) > 1 else save_path()
        data = read_save_file(path) if path else None
        slots = [] if data is None else find_active_slots(data)
    except OSError:
        sys.exit("That save is missing or can't be opened.")
    except ValueError:
        sys.exit("That file isn't a complete Sekiro save.")
    if data is None:
        sys.exit("No Sekiro save was found. Add its location to the command.")
    if not slots:
        sys.exit("That save has no characters.")
    for index in slots:
        print(f"\nSlot {index + 1}")
        print(describe(extract_slot(data, index)))


if __name__ == "__main__":
    main()

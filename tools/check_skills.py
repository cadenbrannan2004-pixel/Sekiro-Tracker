import sys
from pathlib import Path

from sekiro_tracker.app_settings import save_path
from sekiro_tracker.inventory_reader import get_good_quantity, owned_weapon_ids
from sekiro_tracker.save_reader import extract_slot, find_active_slots, read_save_file
from sekiro_tracker.skill_map import SKILLS
from sekiro_tracker.stats_reader import SKILL_POINT_ITEM

POINTS_EARNED_OFFSET = 0x345A8
DANCING_DRAGON_MASK_ITEM = 5510
ATTACK_UPGRADE_COST = 5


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

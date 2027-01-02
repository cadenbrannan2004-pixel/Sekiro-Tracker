import sys
from pathlib import Path

from sekiro_tracker.app_settings import save_path
from sekiro_tracker.inventory_reader import get_good_quantity, owned_weapon_ids
from sekiro_tracker.save_reader import extract_slot, find_active_slots, read_save_file
from sekiro_tracker.skill_map import SKILLS
from sekiro_tracker.stats_reader import SKILL_POINT_ITEM

POINTS_EARNED_OFFSET = 0x345A8
MASK_FRAGMENTS_ITEM = 12500
ATTACK_UPGRADE_COST = 5


def describe(slot_data: bytes) -> str:
    owned = owned_weapon_ids(slot_data)
    unspent = get_good_quantity(slot_data, SKILL_POINT_ITEM)
    if owned is None or unspent is None:
        return "The skills in this slot can't be read."
    earned = int.from_bytes(slot_data[POINTS_EARNED_OFFSET : POINTS_EARNED_OFFSET + 4], "little")
    cost = sum(points for tree in SKILLS.values() for i, (_, points) in tree.items() if i in owned)
    extra = earned - unspent - cost
    upgrades = (
        extra // ATTACK_UPGRADE_COST if get_good_quantity(slot_data, MASK_FRAGMENTS_ITEM) else 0
    )
    fits = extra == upgrades * ATTACK_UPGRADE_COST and extra >= 0
    lines = [
        f"{unspent} unspent, {earned} earned, {cost} spent on skills, {upgrades} attack upgrades",
        "The points add up." if fits else f"The points do NOT add up. {extra} are unexplained.",
    ]
    for tree, skills in SKILLS.items():
        known = [name for i, (name, _) in skills.items() if i in owned]
        missing = [name for i, (name, _) in skills.items() if i not in owned]
        lines.append(f"{tree}: {len(known)} of {len(skills)}")
        lines.append(f"  Learned: {', '.join(known) or 'none'}")
        lines.append(f"  Missing: {', '.join(missing) or 'none'}")
    return "\n".join(lines)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else save_path()
    if path is None:
        sys.exit("No Sekiro save was found. Add its path to the command.")
    data = read_save_file(path)
    for index in find_active_slots(data):
        print(f"\nSlot {index + 1}")
        print(describe(extract_slot(data, index)))


if __name__ == "__main__":
    main()

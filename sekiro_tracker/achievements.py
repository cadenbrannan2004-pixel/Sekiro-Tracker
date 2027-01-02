
from .bead_map import get_bead_state
from .boss_map import get_boss_kills
from .gourd_map import get_gourd_state
from .idol_map import get_areas
from .material_map import get_collected, get_material_runs
from .playthrough import get_playthrough
from .prosthetic_map import get_prosthetic_state, get_prosthetic_upgrades, get_prosthetic_videos
from .quantity_targets import get_quantity_state
from .skill_map import get_skills


def build_report(slot_data: bytes) -> dict:
    owned = get_prosthetic_state(slot_data)
    playthrough = get_playthrough(slot_data)
    quantities = get_quantity_state(slot_data)
    for name, run in get_material_runs(slot_data, playthrough).items():
        quantities[name]["run"] = run
        quantities[name]["collected"] = get_collected(
            slot_data, name, run["found"], quantities[name]["have"]
        )
    return {
        "prayer_beads": get_bead_state(slot_data),
        "gourd_seeds": get_gourd_state(slot_data),
        "prosthetic_tools": {
            "owned": owned,
            "missing": [name for name, has in owned.items() if has is False],
            "upgrades": get_prosthetic_upgrades(slot_data),
            "videos": get_prosthetic_videos(),
        },
        "skills": get_skills(slot_data),
        "quantity_targets": quantities,
        "boss_kills": get_boss_kills(slot_data),
        "playthrough": playthrough,
        "areas": get_areas(slot_data, playthrough),
    }

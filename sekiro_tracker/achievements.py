
from .bead_map import get_bead_state
from .boss_map import get_boss_kills
from .gourd_map import get_gourd_state
from .idol_map import get_areas
from .playthrough import get_playthrough
from .prosthetic_map import get_prosthetic_state, get_prosthetic_upgrades, get_prosthetic_videos
from .quantity_targets import get_quantity_state


def build_report(slot_data: bytes) -> dict:
    owned = get_prosthetic_state(slot_data)
    playthrough = get_playthrough(slot_data)
    return {
        "prayer_beads": get_bead_state(slot_data),
        "gourd_seeds": get_gourd_state(slot_data),
        "prosthetic_tools": {
            "owned": owned,
            "missing": [name for name, has in owned.items() if not has],
            "upgrades": get_prosthetic_upgrades(slot_data),
            "videos": get_prosthetic_videos(),
        },
        "quantity_targets": get_quantity_state(slot_data),
        "boss_kills": get_boss_kills(slot_data),
        "playthrough": playthrough,
        "areas": get_areas(slot_data, playthrough),
    }

from dataclasses import asdict

from .boss_map import REQUIRED_BOSSES
from .event_flags import read_flag
from .route_warnings import CHOICE_OPEN, OWL_FATHER_LATE, OWL_REFUSED, OWL_SIDED

SHARED_STAGES = [
    ["gyoubu"],
    ["genichiro"],
    ["folding_screen_monkeys", "guardian_ape", "corrupted_monk_ghost"],
]
LOYAL_STAGES = [
    ["great_shinobi_owl"],
    ["true_corrupted_monk"],
    ["divine_dragon"],
    ["isshin_sword_saint"],
]
SHURA_STAGES = [["emma"], ["isshin_ashina"]]
OPTIONAL = {"lady_butterfly", "headless_ape", "owl_father", "demon_of_hatred"}
SHURA_ONLY = {"emma", "isshin_ashina"}
LOYAL_ONLY = {
    "great_shinobi_owl",
    "owl_father",
    "true_corrupted_monk",
    "divine_dragon",
    "demon_of_hatred",
    "isshin_sword_saint",
}
ROUTE_BOSSES = SHURA_ONLY | LOYAL_ONLY


def _next_stage(stages: list[list[str]], beaten: dict[str, bool | None]) -> list[str]:
    for stage in stages:
        left = [id for id in stage if beaten[id] is not True]
        if left:
            return left
    return []


def _status(id: str, beaten: dict[str, bool | None], route: str | None, up_next: list[str]) -> str:
    if beaten[id] is True:
        return "beaten"
    if beaten[id] is None or (route is None and id in ROUTE_BOSSES):
        return "unknown"
    if route == "open" and id in ROUTE_BOSSES:
        return "choice"
    if id in (SHURA_ONLY if route == "loyal" else LOYAL_ONLY if route == "shura" else ()):
        return "closed"
    if id == "owl_father" and beaten["divine_dragon"]:
        return "maybe_closed"
    if id in OPTIONAL:
        return "optional"
    return "next" if id in up_next else "ahead"


def get_playthrough(slot_data: bytes) -> dict:
    beaten = {boss.id: read_flag(slot_data, boss.flag) for boss in REQUIRED_BOSSES}
    refused = beaten["great_shinobi_owl"]
    sided = beaten["emma"] or beaten["isshin_ashina"]
    route = None
    if refused is not None and sided is not None and not (refused and sided):
        route = "loyal" if refused else "shura" if sided else "open"

    stages = SHARED_STAGES + {"loyal": LOYAL_STAGES, "shura": SHURA_STAGES}.get(route or "", [])
    up_next = _next_stage(stages, beaten)
    warning = {"open": CHOICE_OPEN, "loyal": OWL_REFUSED, "shura": OWL_SIDED}.get(route or "")
    rows = []
    for boss in REQUIRED_BOSSES:
        status = _status(boss.id, beaten, route, up_next)
        rows.append(
            {
                "id": boss.id,
                "name": boss.name,
                "region": boss.region,
                "status": status,
                "warning": asdict(OWL_FATHER_LATE) if status == "maybe_closed" else None,
            }
        )
    return {
        "bosses": rows,
        "route": route,
        "choice": asdict(warning) if warning else None,
        "choice_next": route == "open" and not up_next,
        "finished": bool(beaten["isshin_sword_saint"] or beaten["isshin_ashina"])
        and route is not None,
    }

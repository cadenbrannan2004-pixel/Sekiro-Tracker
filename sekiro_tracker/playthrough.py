from dataclasses import asdict

from .boss_map import REQUIRED_BOSSES
from .event_flags import read_flag
from .route_warnings import CHOICE_OPEN, OWL_FATHER_LATE, OWL_REFUSED, OWL_SIDED

SHARED_STAGES = [
    ["gyoubu"],
    ["genichiro"],
    ["folding_screen_monkeys", "guardian_ape", "corrupted_monk_ghost", "headless_ape"],
]
LOYAL_STAGES = [
    ["great_shinobi_owl", "owl_father"],
    ["true_corrupted_monk"],
    ["divine_dragon", "demon_of_hatred"],
    ["isshin_sword_saint"],
]
SHURA_STAGES = [["emma"], ["isshin_ashina"]]
OPTIONAL = {"lady_butterfly", "headless_ape", "owl_father", "demon_of_hatred"}
SHURA_ONLY = {id for stage in SHURA_STAGES for id in stage}
LOYAL_ONLY = {id for stage in LOYAL_STAGES for id in stage}
ROUTE_STAGES = {"loyal": LOYAL_STAGES, "shura": SHURA_STAGES}
CLOSED = {"loyal": SHURA_ONLY, "shura": LOYAL_ONLY}


def _find_route(beaten: dict[str, bool | None]) -> str | None:
    if None in beaten.values():
        return None
    loyal = any(beaten[id] for id in LOYAL_ONLY)
    shura = any(beaten[id] for id in SHURA_ONLY)
    if loyal and shura:
        return None
    return "loyal" if loyal else "shura" if shura else "open"


def _split_stages(
    route: str | None, beaten: dict[str, bool | None]
) -> tuple[list[list[str]], list[list[str]]]:
    if route == "open":
        past_gyoubu = any(beaten[id] for stage in SHARED_STAGES[1:] for id in stage)
        ahead = [
            stage
            for stage in SHARED_STAGES[past_gyoubu:]
            if not all(beaten[id] or id in OPTIONAL for id in stage)
        ]
        return [stage for stage in SHARED_STAGES if stage not in ahead], ahead
    if route is None:
        return [], []
    stages = ROUTE_STAGES[route]
    done = max(i for i, stage in enumerate(stages) if any(beaten[id] for id in stage)) + 1
    return SHARED_STAGES + stages[:done], stages[done:]


def _status(
    id: str,
    beaten: dict[str, bool | None],
    route: str | None,
    passed: list[list[str]],
    ahead: list[list[str]],
) -> str:
    if beaten[id] is True:
        return "beaten"
    if route is None:
        return "unknown"
    if route == "open" and id in LOYAL_ONLY | SHURA_ONLY:
        return "choice"
    if id in CLOSED.get(route, ()):
        return "closed"
    if id == "owl_father" and any("divine_dragon" in stage for stage in passed):
        return "maybe_closed"
    if id in OPTIONAL:
        return "optional"
    if any(id in stage for stage in passed):
        return "unknown"
    return "next" if id in ahead[0] else "ahead"


def get_playthrough(slot_data: bytes) -> dict:
    beaten = {boss.id: read_flag(slot_data, boss.flag) for boss in REQUIRED_BOSSES}
    route = _find_route(beaten)
    passed, ahead = _split_stages(route, beaten)
    warning = {"open": CHOICE_OPEN, "loyal": OWL_REFUSED, "shura": OWL_SIDED}.get(route or "")
    rows = []
    for boss in REQUIRED_BOSSES:
        status = _status(boss.id, beaten, route, passed, ahead)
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
        "choice_next": route == "open" and not ahead,
        "finished": route in ROUTE_STAGES and not ahead,
    }

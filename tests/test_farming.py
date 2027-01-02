import json
import re

import pytest

from sekiro_tracker import server
from sekiro_tracker.farming_map import ITEMS, MATERIALS, ROUTES, STAGES, get_farming
from sekiro_tracker.idol_map import AREAS

STAGE_IDS = [stage.id for stage in STAGES]
IDOLS = {idol.name: area.name for area in AREAS for idol in area.idols}
UPGRADE_TOTALS = {
    "scrap-iron": 91,
    "scrap-magnetite": 63,
    "adamantite-scrap": 32,
    "black-gunpowder": 30,
    "yellow-gunpowder": 29,
    "fulminated-mercury": 19,
    "lump-of-fat-wax": 40,
    "lump-of-grave-wax": 17,
    "lapis-lazuli": 10,
    "phantom-kunai": 1,
    "pine-resin-ember": 1,
    "malcontents-ring": 1,
    "sen": 35700,
    "skill-xp": 125,
}


def drop_keys(route) -> list[str]:
    return [drop.rstrip("*") for drop in route.drops]


def test_every_needed_material_is_listed_once_with_its_total() -> None:
    assert [(m.key, m.need) for m in MATERIALS] == list(UPGRADE_TOTALS.items())
    assert {m.kind for m in MATERIALS} == {"farm", "scarce", "once", "reward"}
    assert all(m.note for m in MATERIALS if m.kind == "once")


def test_what_cannot_be_farmed_is_on_the_materials_page() -> None:
    linked = {m.key for m in MATERIALS if m.kind in ("scarce", "once")}
    assert linked == {"lapis-lazuli", "phantom-kunai", "pine-resin-ember", "malcontents-ring"}
    data = get_farming()
    assert all(data["places"][ITEMS[m.key]] for m in MATERIALS if m.kind == "scarce")


def test_each_stage_has_a_route_or_a_reason_for_everything_farmed() -> None:
    for material in MATERIALS:
        covered = {route.stage for route in ROUTES if material.key in route.goals}
        if material.kind in ("scarce", "once"):
            assert not covered and not material.gaps, material.key
            continue
        assert covered.isdisjoint(material.gaps), material.key
        assert covered | set(material.gaps) == set(STAGE_IDS), material.key
        assert all(0 < len(reason) <= 90 for reason in material.gaps.values()), material.key


def test_only_the_late_stage_warns_and_the_summary_keeps_the_choice_hidden() -> None:
    warnings = {stage["id"]: stage["warning"] for stage in get_farming()["stages"]}
    assert warnings["early"] is None and warnings["mid"] is None
    assert not re.search("Owl|Shura|side", warnings["late"]["summary"])
    assert "Owl" in warnings["late"]["detail"] and "Shura" in warnings["late"]["detail"]


def test_routes_are_sent_in_stage_order_with_short_stage_descriptions() -> None:
    assert [route.stage for route in ROUTES] == sorted(
        (r.stage for r in ROUTES), key=STAGE_IDS.index
    )
    assert all(len(stage.when) <= 45 for stage in STAGES)


def test_shorter_route_text_keeps_the_deadline_and_the_doubts() -> None:
    routes = {route.id: route for route in ROUTES}
    wax = next(m for m in MATERIALS if m.key == "lump-of-fat-wax").gaps["early"]
    assert wax.startswith("One player")
    assert routes["senpou-mid"].first.startswith("Try ")
    assert "Some guides" in routes["main-hall-mid"].note
    assert "One wiki" in routes["hidden-forest-mid"].note
    hirata = routes["hirata-second-late"].first
    assert "Father's Bell Charm before you beat the Divine Dragon" in hirata


def test_route_ids_are_unique_and_stable() -> None:
    ids = [route.id for route in ROUTES]
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"[a-z]+(-[a-z]+)*", id) for id in ids)


@pytest.mark.parametrize("route", ROUTES, ids=lambda route: route.id)
def test_a_route_is_complete_and_starts_at_a_real_idol(route) -> None:
    assert route.stage in STAGE_IDS
    assert IDOLS[route.idol] == route.area
    assert route.goals and route.enemies and route.first
    assert route.summary and len(route.summary) <= 200
    assert len(re.findall(r"[.!?](?= |$)", route.summary.replace("Mt.", "Mt"))) <= 2
    for text in (route.summary, route.first, route.ends, route.note):
        assert len(re.findall(r"[.!?](?= |$)", text.replace("Mt.", "Mt"))) <= 3
    keys = drop_keys(route)
    assert len(keys) == len(set(keys)) and set(keys) <= ITEMS.keys()
    farmed = {drop.rstrip("*") for drop in route.drops if drop.endswith("*")}
    assert farmed == set(route.goals) - {"sen", "skill-xp"}


def test_every_item_but_xp_has_its_picture() -> None:
    pictures = {path.stem: path for path in (server.WEB_DIR / "materials").iterdir()}
    assert pictures.keys() == ITEMS.keys() - {"skill-xp"} | {"treasure-carp-scale"}
    assert all(path.read_bytes().startswith(b"\x89PNG") for path in pictures.values())


def test_every_item_is_used() -> None:
    used = {key for route in ROUTES for key in drop_keys(route)}
    assert ITEMS.keys() == used | {material.key for material in MATERIALS}


def test_the_page_gets_the_routes_without_a_save() -> None:
    response = server.app.test_client().get("/api/farming")
    assert response.status_code == 200
    assert response.get_json() == json.loads(json.dumps(get_farming()))
    routes = {route["id"]: route for route in response.get_json()["routes"]}
    assert routes["hirata-bandits-early"]["drops"][:2] == [
        {"key": "black-gunpowder", "farm": True},
        {"key": "scrap-iron", "farm": False},
    ]

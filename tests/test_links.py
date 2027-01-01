import json
import re

import pytest

from sekiro_tracker import app_settings, server
from sekiro_tracker.achievements import build_report
from sekiro_tracker.boss_map import HIDDEN_BOSSES, REQUIRED_BOSSES
from sekiro_tracker.endings import ENDINGS
from sekiro_tracker.farming_map import ROUTES
from sekiro_tracker.idol_map import AREAS
from sekiro_tracker.quantity_targets import QUANTITY_TARGETS


def read_links(pairs: list[tuple[str, dict]]) -> dict[str, dict]:
    assert len(pairs) == len({key for key, _ in pairs}), "an ID is listed twice"
    return dict(pairs)


SOURCE = (server.WEB_DIR / "links.js").read_text(encoding="utf-8")
LINKS = json.loads(
    SOURCE.removeprefix("const LINKS = ").rstrip().removesuffix(";"), object_pairs_hook=read_links
)
KNOWN = {
    "idol": {str(idol.flag) for area in AREAS for idol in area.idols},
    "choice": {"owl"},
    "step": {step.id for ending in ENDINGS for step in ending.requirements},
    "boss": {boss.id for boss in REQUIRED_BOSSES + HIDDEN_BOSSES},
    "item": {str(target.item_id) for target in QUANTITY_TARGETS},
    "page": set(app_settings.SECTIONS),
    "ending": {ending.id for ending in ENDINGS},
    "farm": {route.id for route in ROUTES},
}
WIKIS = r"https://(sekiroshadowsdietwice\.wiki\.fextralife\.com|www\.gamepressure\.com)/\S+"


@pytest.mark.parametrize("key", LINKS)
def test_each_link_has_a_known_id_an_address_and_a_start_time(key: str) -> None:
    kind, _, id = key.partition(":")
    assert id in KNOWN[kind]
    link = LINKS[key]
    assert link.keys() <= {"item", "video", "pictures", "check"}
    assert link["item"]
    assert "video" in link or "pictures" in link
    if "video" in link:
        assert re.fullmatch(r"https://youtu\.be/[\w-]{11}\?t=\d+", link["video"])
    if "pictures" in link:
        assert re.fullmatch(WIKIS, link["pictures"])


def test_the_page_gets_the_ids_the_links_use() -> None:
    report = build_report(bytes(0x100000))
    idols = {str(idol["id"]) for area in report["areas"] for idol in area["idols"]}
    items = {str(info["id"]) for info in report["quantity_targets"].values()}
    assert idols == KNOWN["idol"]
    assert items == KNOWN["item"]


def test_every_video_creator_is_credited_in_the_readme() -> None:
    root = server.WEB_DIR.parent
    app = SOURCE + "".join(p.read_text("utf-8") for p in (root / "sekiro_tracker").glob("*.py"))
    page = (root / "docs/handbook/credits.md").read_text("utf-8")
    rows = re.findall(
        r"\| \[.+?\]\((\S+/@\w+)\) \| \[.+\]\(https://youtu\.be/([\w-]{11})\) \|", page
    )
    assert {video for _, video in rows} == set(re.findall(r"youtu\.be/([\w-]{11})", app))
    readme = (root / "README.md").read_text("utf-8")
    assert {channel for channel, _ in rows} == set(
        re.findall(r"https://www\.youtube\.com/@\w+", readme)
    )

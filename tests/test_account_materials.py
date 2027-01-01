import json
import struct
import subprocess
from pathlib import Path

import pytest
from save_layout import CARRIED, GOOD, SLOT_SIZE, WEAPON, blank_slot, put_item

from sekiro_tracker import (
    PROJECT_ROOT,
    StateFileError,
    account_materials,
    app_settings,
    characters,
    server,
    tracker,
)
from sekiro_tracker.event_flags import BLOCK_OFFSETS
from sekiro_tracker.stats_reader import NG_PLUS_OFFSET, PLAY_TIME_OFFSET, STEAM_ID_OFFSET
from sekiro_tracker.steam_achievements import STEAM_ID64_BASE

SCALE, LAPIS = "Treasure Carp Scale", "Lapis Lazuli"
SHORE, CARP, MOAT = 51000280, 11000450, 51110460
ACCOUNT, OTHER = 76561197960265729, 76561197960265730


def character(
    *flags: int,
    scales: int = 0,
    lapis: int = 0,
    tools: tuple[int, ...] = (),
    ng: int = 0,
    owner: int = 0,
    play_time: int = 0,
) -> bytes:
    data = blank_slot()
    for flag in flags:
        bit = flag % 1000
        word = BLOCK_OFFSETS[flag // 1000] + bit // 32 * 4
        value = struct.unpack_from("<I", data, word)[0] | 1 << (31 - bit % 32)
        struct.pack_into("<I", data, word, value)
    for item, amount in ((10000, scales), (6400, lapis)):
        if amount:
            put_item(data, CARRIED["new"], GOOD, item, amount)
    for tool in tools:
        put_item(data, CARRIED["new"], WEAPON, tool)
    data[NG_PLUS_OFFSET] = ng
    struct.pack_into("<Q", data, STEAM_ID_OFFSET, owner)
    struct.pack_into("<I", data, PLAY_TIME_OFFSET, play_time)
    return bytes(data)


def unreadable(*flags: int) -> bytes:
    data = bytearray(character(*flags))
    struct.pack_into("<I", data, 0x33F8C, 0)
    return bytes(data)


class Tracker:
    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.root = root
        self.state = root / "achievement_state.json"
        self.record = root / "account_materials.json"
        self.copy = root / "account_materials.backup.json"
        monkeypatch.setattr(tracker, "OUTPUT_PATH", self.state)

    def read(self, *characters: bytes, account: int | str = ACCOUNT) -> dict:
        data = bytearray(0xA00484 + 10)
        data[0] = 1
        for index, slot in enumerate(characters):
            data[0xA00484 + index] = 1
            start = 0x310 + index * 0x100010
            data[start : start + SLOT_SIZE] = slot
        save = self.root / str(account) / "S0000.sl2"
        save.parent.mkdir(parents=True, exist_ok=True)
        save.write_bytes(data)
        tracker.update_snapshot(save, None)
        return self.shown()

    def read_with_error(self, *characters: bytes, account: int | str = ACCOUNT) -> dict:
        with pytest.raises(StateFileError):
            self.read(*characters, account=account)
        return self.shown()

    def shown(self) -> dict:
        return json.loads(self.state.read_text())["account_materials"]


@pytest.fixture
def app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Tracker:
    return Tracker(tmp_path, monkeypatch)


def total(shown: dict, material: str = SCALE) -> tuple[int | None, bool]:
    return shown[material]["total"], shown[material]["at_least"]


def collected(app: Tracker, material: str, slot: bytes) -> tuple[int | None, bool]:
    app.read(slot)
    report = json.loads(app.state.read_text())["slots"]["0"]["report"]
    row = report["quantity_targets"][material]["collected"]
    return row["amount"], row["at_least"]


def test_characters_are_added_up(app: Tracker) -> None:
    assert total(app.read(character(SHORE, CARP), character(SHORE))) == (3, False)


def test_spending_does_not_lower_the_total(app: Tracker) -> None:
    flags = (SHORE, CARP, MOAT, 71501070, 71501071)
    assert total(app.read(character(*flags, scales=5))) == (5, False)
    assert total(app.read(character(*flags, 71001000))) == (5, False)


@pytest.mark.parametrize(
    ("flags", "spent"),
    [
        ((71001000,), 5),
        ((71001010,), 2),
        ((71001020,), 7),
        ((71001040,), 1),
        ((72501000,), 12),
        ((72501020,), 6),
        ((72501021,), 12),
        ((72501030,), 1),
        ((71001000, 72501000, 72501021), 29),
    ],
)
def test_scales_spent_in_new_game_plus(app: Tracker, flags: tuple[int, ...], spent: int) -> None:
    assert collected(app, SCALE, character(*flags, ng=2, scales=3)) == (spent + 3, True)


@pytest.mark.parametrize(
    ("tools", "spent"),
    [
        ((70500,), 2),
        ((73300,), 3),
        ((72300,), 3),
        ((75300,), 2),
        ((70500, 72300, 73300, 75300), 10),
    ],
)
def test_lapis_spent_on_upgrades(app: Tracker, tools: tuple[int, ...], spent: int) -> None:
    assert collected(app, LAPIS, character(tools=(70000, *tools), lapis=1, ng=3)) == (
        spent + 1,
        True,
    )


def test_found_and_kept_are_not_added_together(app: Tracker) -> None:
    assert collected(app, SCALE, character(SHORE, CARP, scales=2)) == (2, False)
    assert collected(app, SCALE, character(SHORE, CARP, scales=9, ng=1)) == (9, True)
    assert collected(app, SCALE, character(SHORE, scales=4)) == (4, True)


def test_new_game_plus_keeps_the_total_and_places(app: Tracker) -> None:
    app.read(character(SHORE, CARP, MOAT))
    shown = app.read(character(MOAT, ng=1))
    assert total(shown) == (3, True)
    assert shown[SCALE]["places"] == {str(flag): 1 for flag in (SHORE, CARP, MOAT)}


def test_a_deleted_character_and_an_empty_save_keep_the_total(app: Tracker) -> None:
    app.read(character(SHORE, CARP), character(MOAT))
    assert total(app.read(character(MOAT))) == (3, True)
    assert total(app.read()) == (3, True)
    assert total(app.read(character(MOAT, SHORE, CARP, 11000451, 11000452))) == (5, True)


def test_a_replaced_character_with_the_same_count_is_noticed(app: Tracker) -> None:
    app.read(character(SHORE, CARP))
    shown = app.read(character(MOAT, 11000451))
    assert total(shown) == (2, True)
    assert len(shown[SCALE]["places"]) == 4


def test_accounts_are_separate(app: Tracker) -> None:
    app.read(character(SHORE, CARP))
    assert total(app.read(character(MOAT), account=OTHER)) == (1, False)
    assert total(app.read(character(SHORE, CARP))) == (2, False)


def test_a_copy_outside_the_steam_folder_uses_the_owner_in_the_save(app: Tracker) -> None:
    app.read(character(SHORE, CARP))
    shown = app.read(character(SHORE, owner=ACCOUNT), account="copies")
    assert (total(shown), shown[SCALE]["saved"]) == ((2, True), True)


@pytest.mark.parametrize("folder", ["20270101", "0", str(STEAM_ID64_BASE), "202701010000000000"])
def test_a_folder_number_that_is_not_a_steam_id_uses_the_owner_in_the_save(
    app: Tracker, folder: str
) -> None:
    app.read(character(SHORE, CARP))
    shown = app.read(character(SHORE, owner=ACCOUNT), account=folder)
    assert (total(shown), shown[SCALE]["saved"]) == ((2, True), True)
    assert json.loads(app.state.read_text())["account"] == str(ACCOUNT)
    assert list(json.loads(app.record.read_text())) == [str(ACCOUNT)]


def test_two_accounts_in_folders_with_the_same_date_stay_apart(app: Tracker) -> None:
    mine, theirs = character(SHORE, CARP, owner=ACCOUNT), character(MOAT, owner=OTHER)
    assert total(app.read(mine, account="one/20270101")) == (2, False)
    assert total(app.read(theirs, account="two/20270101")) == (1, False)
    assert total(app.read(mine, account="one/20270101")) == (2, False)
    assert set(json.loads(app.record.read_text())) == {str(ACCOUNT), str(OTHER)}


def test_a_total_saved_under_a_date_is_kept_but_not_used(app: Tracker) -> None:
    app.read(character(SHORE, CARP, MOAT))
    dated = json.loads(app.record.read_text())[str(ACCOUNT)]
    for file in (app.record, app.copy):
        file.write_text(json.dumps({"20270101": dated}))
    shown = app.read(character(SHORE, owner=ACCOUNT), account="20270101")
    assert total(shown) == (1, False)
    for file in (app.record, app.copy):
        records = json.loads(file.read_text())
        assert set(records) == {"20270101", str(ACCOUNT)}
        assert records["20270101"] == dated


@pytest.mark.parametrize("owner", [20270101, STEAM_ID64_BASE, STEAM_ID64_BASE + 2**32])
def test_an_owner_in_the_save_that_is_not_a_steam_id_is_unknown(app: Tracker, owner: int) -> None:
    app.read(character(SHORE, CARP, MOAT))
    files = [app.record, app.copy, app.root / "characters.json"]
    for file in files:
        file.write_text(file.read_text().replace(str(ACCOUNT), str(owner)))
    before = [file.read_text() for file in files]
    shown = app.read(character(SHORE, owner=owner), account="backup")
    assert (total(shown), shown[SCALE]["saved"]) == ((1, True), False)
    assert json.loads(app.state.read_text())["account"] is None
    assert [file.read_text() for file in files] == before


@pytest.mark.parametrize("folder", ["copies", "20270101"])
def test_an_unknown_owner_is_not_saved(app: Tracker, folder: str) -> None:
    mixed = [character(SHORE, owner=ACCOUNT), character(CARP, owner=OTHER)]
    for slots in ([character(SHORE)], mixed):
        shown = app.read(*slots, account=folder)
        assert shown[SCALE]["saved"] is False and shown[SCALE]["at_least"] is True
        assert not app.record.exists()


def test_unreadable_items_never_lower_or_mark_the_record(app: Tracker) -> None:
    app.read(character(SHORE, CARP, 52500930, lapis=1))
    before = app.record.read_text()
    shown = app.read(unreadable(SHORE))
    assert total(shown) == (2, True)
    assert app.record.read_text() == before
    assert total(app.read(character(SHORE, CARP, 52500930))) == (2, False)


def test_nothing_readable_is_unknown_until_there_is_a_record() -> None:
    row = {
        "collected": {"amount": None, "at_least": True, "readable": False},
        "run": {"areas": []},
    }
    report = {"quantity_targets": {SCALE: row, LAPIS: row}}
    now = account_materials._seen_now(SCALE, {"0": {"stats": {}, "report": report}})
    empty = {"total": 0, "at_least": False, "places": {}}
    assert account_materials._show(empty, now, True)["total"] is None
    assert account_materials._show(empty | {"total": 4}, now, True)["total"] == 4


@pytest.mark.parametrize(
    "damage",
    [
        "{",
        "[]",
        '{"1": []}',
        '{"1": {"Lapis Lazuli": 3}}',
        '{"1": {"Lapis Lazuli": {"total": "3", "at_least": false, "places": {}}}}',
        '{"1": {"Lapis Lazuli": {"total": -1, "at_least": false, "places": {}}}}',
        '{"1": {"Lapis Lazuli": {"total": 3, "at_least": false, "places": {"1": null}}}}',
        '{"1": {"Lapis Lazuli": {"total": 3, "at_least": false, "places": {}, "slots": []}}}',
        '{"1": {"Lapis Lazuli": {"total": 3, "at_least": false, "places": {}, "slots": {"0": 1}}}}',
    ],
)
def test_a_damaged_record_is_reported_and_left_alone(app: Tracker, damage: str) -> None:
    app.record.write_text(damage)
    with pytest.raises(StateFileError, match="account_materials.json"):
        app.read(character(SHORE))
    assert app.record.read_text() == damage and not app.copy.exists()
    shown = app.shown()
    assert total(shown) == (1, True) and shown[SCALE]["saved"] is False
    assert total(shown, LAPIS) == (None, True)


def test_when_nothing_can_be_written_every_file_is_kept(
    app: Tracker, monkeypatch: pytest.MonkeyPatch
) -> None:
    app.read(character(SHORE))
    before = app.record.read_text(), app.state.read_text()
    monkeypatch.setattr("sekiro_tracker.os.replace", lambda *_: (_ for _ in ()).throw(OSError()))
    with pytest.raises(OSError):
        app.read(character(SHORE, CARP))
    assert (app.record.read_text(), app.state.read_text()) == before


def test_unknown_entries_in_the_record_are_kept(app: Tracker) -> None:
    app.read(character(SHORE))
    records = json.loads(app.record.read_text())
    extra = {"total": 1, "at_least": False, "places": {}}
    records[str(ACCOUNT)]["Something else"] = extra
    records[str(OTHER)] = {"Something else": extra}
    app.record.write_text(json.dumps(records))
    app.read(character(SHORE, CARP))
    after = json.loads(app.record.read_text())
    assert after[str(OTHER)] == {"Something else": extra}
    assert after[str(ACCOUNT)]["Something else"] == extra


def test_an_unreadable_character_with_nothing_found_is_unknown(app: Tracker) -> None:
    assert total(app.read(unreadable())) == (None, True)
    assert total(app.read(unreadable(), character(SHORE))) == (1, True)
    assert total(app.read(character(), character(SHORE))) == (1, False)


def test_lapis_says_how_many_one_character_needs(app: Tracker) -> None:
    app.read(character())
    rows = json.loads(app.state.read_text())["slots"]["0"]["report"]["quantity_targets"]
    assert (rows[LAPIS]["needed"], rows[SCALE]["needed"]) == (10, 0)


@pytest.mark.parametrize("survivor", [0, 1])
def test_a_deleted_character_is_noticed_when_another_catches_up(
    app: Tracker, survivor: int
) -> None:
    app.read(character(SHORE), character(SHORE))
    grown = character(SHORE, CARP)
    slots = [grown] if survivor == 0 else [character(), grown]
    assert total(app.read(*slots)) == (2, True)
    assert total(app.read(*slots)) == (2, True)


def test_a_drop_hidden_by_another_character_is_noticed(app: Tracker) -> None:
    app.read(character(SHORE, CARP), character(SHORE))
    assert total(app.read(character(SHORE), character(SHORE, CARP))) == (3, True)


def test_a_reused_slot_is_noticed_when_play_time_goes_back(app: Tracker) -> None:
    app.read(character(SHORE, CARP, play_time=9000))
    assert total(app.read(character(SHORE, CARP, play_time=9001))) == (2, False)
    assert total(app.read(character(SHORE, CARP, MOAT, play_time=5000))) == (3, True)


def test_a_reused_slot_is_noticed_when_a_place_is_gone(app: Tracker) -> None:
    app.read(character(SHORE), character(CARP, play_time=100))
    replaced = character(MOAT, SHORE, play_time=200)
    assert total(app.read(character(SHORE, CARP), replaced)) == (4, True)


def test_a_reused_slot_that_overtakes_everything_cannot_be_noticed(app: Tracker) -> None:
    app.read(character(SHORE, play_time=100))
    assert total(app.read(character(SHORE, CARP, play_time=200))) == (2, False)


def test_a_new_character_is_not_a_loss(app: Tracker) -> None:
    app.read(character(SHORE, play_time=50))
    assert total(app.read(character(SHORE, play_time=60), character(CARP))) == (2, False)


def test_a_character_only_seen_unreadable_still_counts_as_lost(app: Tracker) -> None:
    app.read(character(SHORE), unreadable(SHORE))
    assert total(app.read(character(SHORE, CARP))) == (2, True)


def test_a_record_without_slots_still_loads(app: Tracker) -> None:
    app.read(character(SHORE, CARP))
    records = json.loads(app.record.read_text())
    for entry in records[str(ACCOUNT)].values():
        del entry["slots"]
    app.record.write_text(json.dumps(records))
    assert total(app.read(character(SHORE, CARP, MOAT))) == (3, False)
    assert json.loads(app.record.read_text())[str(ACCOUNT)][SCALE]["slots"]["0"]["amount"] == 3


@pytest.mark.parametrize("damage", ["{", '{"1": []}'])
def test_a_damaged_record_uses_the_copy_for_every_account(app: Tracker, damage: str) -> None:
    app.read(character(SHORE), character(CARP))
    app.record.write_text(damage)
    warned = app.read_with_error(character(SHORE))
    assert total(warned) == (2, True) and warned[SCALE]["saved"] is False
    assert warned[SCALE]["places"] == {str(SHORE): 1, str(CARP): 1}
    assert total(app.read_with_error(character(MOAT), account=OTHER)) == (1, True)
    assert total(app.read_with_error(character(SHORE))) == (2, True)
    assert app.record.read_text() == damage
    app.record.unlink()
    assert total(app.read(character(SHORE))) == (2, True)
    assert total(app.read(character(MOAT), account=OTHER)) == (1, False)
    assert app.shown()[SCALE]["saved"] is True
    assert app.record.read_text() == app.copy.read_text()


def test_progress_made_while_the_record_is_damaged_is_kept(app: Tracker) -> None:
    app.read(character(SHORE))
    good = app.record.read_text()
    app.record.write_text("{")
    assert total(app.read_with_error(character(SHORE, CARP, MOAT))) == (3, True)
    app.record.write_text(good)
    assert total(app.read(character(SHORE, CARP, MOAT))) == (3, False)
    assert total(app.read(character(SHORE, ng=1))) == (3, True)


@pytest.mark.parametrize("missing", ["record", "copy"])
def test_a_missing_file_is_restored_from_the_other(app: Tracker, missing: str) -> None:
    app.read(character(SHORE, CARP))
    app.read(character(MOAT), account=OTHER)
    before = app.record.read_text()
    getattr(app, missing).unlink()
    assert total(app.read(character(MOAT), account=OTHER)) == (1, False)
    assert app.record.read_text() == app.copy.read_text() == before


@pytest.mark.parametrize(("record", "copy"), [("{", "{"), ("{", None), (None, "{")])
def test_nothing_usable_is_never_exact_and_changes_nothing(
    app: Tracker, record: str | None, copy: str | None
) -> None:
    for path, text in ((app.record, record), (app.copy, copy)):
        if text:
            path.write_text(text)
    shown = app.read_with_error(character(SHORE))
    assert total(shown) == (1, True) and total(shown, LAPIS) == (None, True)
    assert shown[SCALE]["saved"] is False
    for path, text in ((app.record, record), (app.copy, copy)):
        assert path.read_text() == text if text else not path.exists()


def test_a_damaged_copy_is_left_alone_while_the_record_works(app: Tracker) -> None:
    app.read(character(SHORE))
    app.copy.write_text("{")
    shown = app.read_with_error(character(SHORE, CARP))
    assert total(shown) == (2, False) and shown[SCALE]["saved"] is True
    assert app.copy.read_text() == "{"
    assert json.loads(app.record.read_text())[str(ACCOUNT)][SCALE]["total"] == 2


@pytest.mark.parametrize("failing", [("record",), ("copy",), ("record", "copy")])
def test_a_failed_record_write_does_not_stop_the_page(
    app: Tracker, monkeypatch: pytest.MonkeyPatch, failing: tuple[str, ...]
) -> None:
    app.read(character(SHORE))
    before = app.record.read_text()
    save = account_materials.save_json
    blocked = [getattr(app, name) for name in failing]

    def write(path: Path, data: dict) -> None:
        if path in blocked:
            raise PermissionError
        save(path, data)

    with monkeypatch.context() as patch:
        patch.setattr(account_materials, "save_json", write)
        for flags in ((SHORE, CARP), (SHORE, CARP, MOAT)):
            shown = app.read_with_error(character(*flags))
            exact = app.record not in blocked
            assert total(shown) == (len(flags), not exact)
            assert shown[SCALE]["saved"] is exact
            slots = json.loads(app.state.read_text())["slots"]
            run = slots["0"]["report"]["quantity_targets"][SCALE]["run"]
            assert run["found"] == len(flags)
        for path in (app.record, app.copy):
            assert (path.read_text() == before) is (path in blocked)
    shown = app.read(character(SHORE, CARP, MOAT))
    assert total(shown) == (3, False) and shown[SCALE]["saved"] is True
    assert app.record.read_text() == app.copy.read_text() != before


def test_a_crash_between_the_two_writes_loses_nothing(app: Tracker) -> None:
    app.read(character(SHORE))
    older = app.copy.read_text()
    app.read(character(SHORE, CARP))
    app.copy.write_text(older)
    assert total(app.read(character(SHORE, ng=1))) == (2, True)
    assert app.record.read_text() == app.copy.read_text()


@pytest.mark.parametrize("older", ["record", "copy"])
def test_an_older_file_never_lowers_the_other(app: Tracker, older: str) -> None:
    app.read(character(SHORE, play_time=10))
    app.read(character(MOAT), account=OTHER)
    path = getattr(app, older)
    before = path.read_text()
    app.read(character(SHORE, CARP, play_time=20))
    path.write_text(before)
    app.read(character(MOAT), account=OTHER)
    entry = json.loads(app.record.read_text())[str(ACCOUNT)][SCALE]
    assert (entry["total"], entry["at_least"]) == (2, False)
    assert entry["places"] == {str(SHORE): 1, str(CARP): 1}
    assert app.record.read_text() == app.copy.read_text()


def test_a_loss_is_noticed_when_only_an_older_copy_is_left(app: Tracker) -> None:
    app.read(character(SHORE), character(CARP))
    older = app.copy.read_text()
    app.read(character(SHORE, MOAT))
    app.record.write_text("{")
    app.copy.write_text(older)
    app.read_with_error(character(SHORE, MOAT))
    app.record.unlink()
    assert total(app.read(character(SHORE, MOAT))) == (2, True)


def test_the_page_never_gets_the_record_or_its_account(
    app: Tracker, monkeypatch: pytest.MonkeyPatch
) -> None:
    web = app.root / "web"
    web.mkdir()
    monkeypatch.setattr(server, "WEB_DIR", web)
    monkeypatch.setattr(server, "STATE_PATH", app.state)
    save = app.root / str(ACCOUNT) / "S0000.sl2"
    monkeypatch.setattr(app_settings, "save_path", lambda: save)
    app.read(character(SHORE))
    app.read()
    client = server.app.test_client()
    response = client.get("/api/state")
    assert response.status_code == 200
    assert str(ACCOUNT) not in response.text
    assert total(response.get_json()["account_materials"]) == (1, True)
    for name in (app.record.name, app.copy.name):
        assert (app.root / name).exists()
        for url in (f"/{name}", f"/../{name}", f"/%2e%2e/{name}", f"/..%2f{name}"):
            assert client.get(url).status_code == 404


def test_state_files_and_their_temporary_files_are_ignored_by_git() -> None:
    paths = [
        server.STATE_PATH,
        PROJECT_ROOT / characters.FILE_NAME,
        PROJECT_ROOT / characters.OLD_ENDINGS,
        PROJECT_ROOT / characters.OLD_NAMES,
        app_settings.SETTINGS_PATH,
        PROJECT_ROOT / account_materials.FILE_NAME,
        PROJECT_ROOT / account_materials.COPY_NAME,
        PROJECT_ROOT / "boss_state.json",
    ]
    names = [name for path in paths for name in (path.name, path.with_suffix(".tmp").name)]
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", *names],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.stdout.split() == names

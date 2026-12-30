# Save research

These are the current parser assumptions. Record the game version and evidence when verifying a mapping. The public README reports testing on game version 1.06.

## Where to investigate

| Question | Implementation |
| --- | --- |
| Which characters exist? | [Save reader](../../sekiro_tracker/save_reader.py) reads ten active bytes at `0xA00484`. Slots start at `0x310`, with size `0x100000` and stride `0x100010`. Deleted slots can retain data. Files too short to hold these bytes, or with an all-zero header, are rejected as incomplete. |
| Was a location collected? | [Flag reader](../../sekiro_tracker/event_flags.py) maps block 6 at slot offset `0x334`, block 9 at `0x4B4`, and the map blocks that hold [idol flags](#idol-flags). It reads little-endian 32-bit words with the highest bit first. Unknown blocks and data too short to hold the flag return `None`. See [beads](../../sekiro_tracker/bead_map.py) and [seeds](../../sekiro_tracker/gourd_map.py). |
| What does the character own? | [Inventory reader](../../sekiro_tracker/inventory_reader.py) uses 16-byte records across carried inventory, key items, and storage. See [prosthetics](../../sekiro_tracker/prosthetic_map.py) and [held materials and texts](../../sekiro_tracker/quantity_targets.py). A material's quantity is what is held now, not what was ever collected. |
| Was an achievement unlocked? | [Steam reader](../../sekiro_tracker/steam_achievements.py) associates local schema entries with account stats using English names. [Boss mappings](../../sekiro_tracker/boss_map.py) use these for bosses with an achievement, and the save for the other three. Account unlocks do not establish current-run kills. |
| Which idols are found this run? | [The idol map](../../sekiro_tracker/idol_map.py) reads the [idol flags](#idol-flags) and takes route closures from the run view. |
| Which bosses are beaten this run? | [The run view](../../sekiro_tracker/playthrough.py) reads the [boss flags](#boss-flags) for the selected character. |

[Character identity and NG+ research](character-identity.md) covers account ownership, play time, checksums, and slot reuse.

## Achievement catalog

[The catalog](../../sekiro_tracker/achievement_catalog.py) holds the 34 English names and descriptions from [Steam's public achievement page for app 814380](https://steamcommunity.com/stats/814380/achievements/?l=english), read on 2026-12-29. The page's embedded data includes the 23 hidden achievements. Status is matched by name against the English names in Steam's local schema. A live schema has not been compared yet.

[Achievement requirements](achievement-requirements.md) covers what each one needs, what can lock it out, and candidate IDs for tracking it. The app's [route warnings](../../sekiro_tracker/route_warnings.py) and ending steps are based on it. None of that guidance has been checked in the game.

Three achievements show the selected character's pieces. The set sizes were checked against published guides, not in game.

| Achievement | Pieces | What the count does not show |
| --- | --- | --- |
| Peak Physical Strength | [40 prayer beads](https://www.powerpyx.com/sekiro-shadows-die-twice-all-prayer-bead-locations/) | Whether the beads were used at an idol |
| Ultimate Healing Gourd | [9 gourd seeds](https://www.powerpyx.com/sekiro-shadows-die-twice-all-gourd-seed-locations/) | Whether the seeds were given to Emma |
| All Prosthetic Tools | [10 base tools](https://www.powerpyx.com/sekiro-shadows-die-twice-all-prosthetic-tool-locations/) | Tools picked up but not yet fitted |

## Boss flags

Each main boss sets one flag when beaten, and the flags clear when New Game+ starts. **This is confirmed on public saves from seven people, but not yet on the owner's PC.**

| Flag | Boss | Flag | Boss |
| --- | --- | --- | --- |
| 9301 | Gyoubu | 9309 | True Corrupted Monk |
| 9302 | Lady Butterfly | 9310 | Divine Dragon |
| 9303 | Genichiro | 9312 | Isshin, the Sword Saint |
| 9304 | Guardian Ape | 9313 | Demon of Hatred |
| 9305 | Folding Screen Monkeys | 9315 | Emma |
| 9306 | Corrupted Monk, Ashina Depths | 9316 | Isshin Ashina |
| 9307 | Headless Ape | 9317 | Owl (Father) |
| 9308 | Great Shinobi Owl | | |

**Where the IDs come from** — [SoulSplitter's boss list](https://github.com/FrankvdStam/SoulSplitter/blob/main/src/SoulMemory/Sekiro/Boss.cs), which reads them from the running game. Blocks are 0x80 bytes apart, so block 9 follows from block 6.

**Evidence** — 26 different character snapshots, all with valid checksums:

- In all 21 first-playthrough snapshots, the flags match the boss Memories and Remnants held, with no exceptions.
- Saves named after a story point have the bosses before that point beaten, and none after it.
- One NG+4 character has only Gyoubu's flag but holds all 14 Remnants and all 40 beads. Later NG+3 saves from one player show the run advancing.
- One NG+2 character finished the Shura route with both of its bosses beaten and none of the loyal ones.

| Claim | Confidence |
| --- | --- |
| Block 9 position and the flags for 10 bosses | High. Each matches its own Memory or Remnant in first playthroughs. |
| Demon of Hatred, the Sword Saint, and Owl (Father) | Medium. Both first playthroughs with these flags have all three. NG+3 saves show them set separately, but their items no longer prove which is which. |
| Emma and Isshin Ashina | Medium. The only save with these flags is the finished NG+2 Shura run. |
| Flags clear in New Game+ | High. Seen in saves from three people. |
| Memories and Remnants survive New Game+ | High for Remnants. No New Game+ save held an unused Memory. |

**Item order** — Memories are goods 5200 to 5213 and Remnants 5300 to 5313, with matching last digits: 00 Gyoubu, 01 Lady Butterfly, 02 Genichiro, 03 Folding Screen Monkeys, 04 Guardian Ape, 05 Corrupted Monk in Ashina Depths, 06 Great Shinobi Owl, 07 Owl (Father), 08 True Corrupted Monk, 09 Divine Dragon, 10 Demon of Hatred, 11 Isshin the Sword Saint, 12 Isshin Ashina, 13 Headless Ape. The [published names](achievement-requirements.md#candidate-ids) settle 10 and 11, because every save here has both or neither. The app uses only 05, 12, and 13. Emma has no item.

**Not visible** — Siding with Owl sets none of these flags. The route is known only once a boss found on one route is beaten.

**How the app reads a route** — Any boss found on only one route proves that route, even if an earlier boss on it has no flag. That earlier boss then shows as unknown, because the story should already be past it. Gyoubu is treated the same way once any later boss before Owl's question is beaten. Lady Butterfly doesn't count, because her fight is separate. Genichiro is not assumed beaten when a boss listed after him is, because PowerPyx describes visiting Senpou Temple before him. No public save shows one of those bosses beaten first. If bosses from both routes are beaten, or any boss flag can't be read, the app shows only what is beaten and marks the rest unknown.

## Idol flags

Each Sculptor's Idol sets one flag when found, and the flags clear when New Game+ starts. **This is confirmed on the same public saves as the boss flags, but not yet on the owner's PC.**

**Where the IDs come from** — [SoulSplitter's idol list](https://github.com/FrankvdStam/SoulSplitter/blob/main/src/SoulMemory/Sekiro/Idol.cs) names 55 idols with eight-digit flags. The first five digits are the map block and the last three are the flag. Each map has a group of `0x500` bytes at slot offset `0x34 + n * 0x500`. Within a block, bits are read as for every other flag.

| Map block | n | Area | Idols | Snapshots with an idol there | Least seen idol |
| --- | --- | --- | --- | --- | --- |
| 11100 | 3 | Ashina Outskirts | 8 | 24 | Flames of Hatred, 3 |
| 11000 | 2 | Hirata Estate | 6 | 16 | Hidden Temple, 4 |
| 11110, 11120 | 4, 5 | Ashina Castle | 10 | 21 | Near Secret Passage, 6 |
| 11300 | 8 | Abandoned Dungeon | 2 | 15 | Bottomless Hole, 14 |
| 12000 | 13 | Senpou Temple | 7 | 16 | Sunken Valley Cavern, 11 |
| 11700 | 11 | Sunken Valley | 6 | 17 | Guardian Ape's Watering Hole, 14 |
| 11500, 11700 | 9, 11 | Ashina Depths | 7 | 14 | Guardian Ape's Burrow, 12 |
| 12500 | 14 | Fountainhead Palace | 9 | 8 | Feeding Grounds, 3 |

**Evidence** — the same 26 snapshots:

- All 55 flags are set in at least one save, at the predicted position.
- The order fits the story. Saves from before Gyoubu have only Outskirts idols. Fountainhead Palace appears only after Great Shinobi Owl.
- One NG+4 character who holds every Remnant has idols in only three areas, so the flags clear.
- [Hold To Reset's list](https://holdtoreset.com/all-sculptors-idols-locations-list-in-sekiro-shadows-die-twice/) has the same 55 idols in the same areas. No missing idol was found. The app uses its name for Ashina Castle Gate Fortress.

| Claim | Confidence |
| --- | --- |
| Block positions and areas | High for all eight areas. |
| Idol names within an area | Medium. They come from SoulSplitter. No save shows one idol being lit on its own. |
| Flames of Hatred opens after the Divine Dragon | High. It stands by the Demon of Hatred's arena, which [Fandom](https://sekiro.fandom.com/wiki/Demon_of_Hatred) says is closed off until the final invasion. All 3 snapshots with it fit. |
| Fountainhead Palace needs Great Shinobi Owl | High. Several guides say [siding with Owl closes it](achievement-requirements.md). All 8 snapshots with an idol there fit. |
| Flags clear in New Game+ | High. |

**Not gated by a boss** — Two late idols look tied to a boss in the samples, but the sources don't support a rule, so the app just says "Not found yet":

- Hirata Estate's Hidden Temple. [PowerPyx's walkthrough](https://www.powerpyx.com/sekiro-shadows-die-twice-hirata-estate-walkthrough/) says it appears after Lady Butterfly. The 4 snapshots with it all have Owl (Father) beaten too, but that alone proves nothing.
- Near Secret Passage. Guides pick it up on the way to the final boss, but none says it is closed before then, and the game's scripts switch it off in the first invasion, which suggests it can exist earlier.

**Idols that stop working** — [Fandom](https://sekiro.fandom.com/wiki/Mortal_Blade) says every castle idol except Abandoned Dungeon Entrance is unavailable during the first invasion. In these saves the found flag stays set, so the app still shows them as found and adds a short note. Among the first 100 flags of each block, the only others set are at the idol's ID plus 10. Higher numbers in these blocks hold many unrelated flags. The plus 10 flags appear in 12 snapshots, on castle and outskirts idols and Guardian Ape's Burrow, then clear in later saves. This fits an idol being out of use, and [event notes published with a randomizer](https://github.com/thefifthmatt/SoulsRandomizers/blob/master/dists/Base/events.txt) show the first invasion switching off the same castle idols. The found flag was also set each time, except for Near Secret Passage in some saves. This is a candidate only, and the app doesn't use it.

**How the app reads areas** — No idol found means only "No idols found yet". The player may still have walked through, so the app never says an area was not reached. Fountainhead Palace is cut off only when the save proves the Shura route. If boss flags contradict each other, idols that depend on a boss are unknown unless found. An idol never decides the route.

## Item pickup flags · candidates only

Nothing in the app uses these. Pickup flags such as 51000xxx follow the same layout with `n + 66`, so 51000xxx is at `0x34 + 68 * 0x500`. Area 0 is at n = 67. They clear in New Game+.

They were compared with [SoulSplitter's wiki pickup list](https://github.com/FrankvdStam/SoulSplitter/wiki/Sekiro-item-pickup-flags), counting each flag set in at least one of the 26 snapshots:

| Blocks covered | Listed IDs | Listed and set | Set but not listed |
| --- | --- | --- | --- |
| All 100 blocks: the ten that start at each of 50000, 51000, 51100, 51110, 51120, 51300, 51500, 51700, 52000, and 52500 | 806 | 706 | 110 |
| Only 50002, 50003, 50006, 51000, 51100, 51110, 51112, 51120, 51300, 51500, 51700, 52000, and 52500 | 787 | 704 | 1 |

So the layout is sound, but these blocks also hold flags the list does not name. Most of those are in the second block of each map, such as 52001 and 51701. Most entries have no item name, so each would need to be identified before use.

## Verify a candidate mapping

1. Record the game build, NG cycle, slot index, objective, and expected change. Keep identifying information private.
2. Capture a local before snapshot after returning to the main menu. Perform one action, return to the menu, then capture the after snapshot.
3. Compare snapshots with [find_offset.py](../../tools/find_offset.py) or [scan_offset.py](../../tools/scan_offset.py). Consult each script's help for arguments.
4. Repeat with an independent example and a control where the objective stays unchanged. Check persistence after reload and NG+ if relevant.
5. Record the result below or in a linked research note. Add a synthetic regression case before relying on a mapping. Keep raw saves local.

| Objective ID | Build and cycle | Evidence source | Expected vs observed | Control | Confidence | Test or next step |
| --- | --- | --- | --- | --- | --- | --- |
| Template | — | Flag, item, Steam, or manual | — | — | Candidate or verified | — |

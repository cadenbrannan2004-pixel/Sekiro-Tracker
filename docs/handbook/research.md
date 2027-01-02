# Save research

These are the current parser assumptions. Record the game version and evidence when verifying a mapping. The public README says the earlier version was tested on game version 1.06.

## Where to investigate

| Question | Implementation |
| --- | --- |
| Which characters exist? | [Save reader](../../sekiro_tracker/save_reader.py) reads ten active bytes at `0xA00484`. Slots start at `0x310`, with size `0x100000` and stride `0x100010`. Deleted slots can retain data. Files too short to hold these bytes, or with an all-zero header, are rejected as incomplete. All 28 copies of public saves, from seven people, are 11,928,528 bytes and use only 0 and 1 for the active bytes. So other values are rejected as damaged, and files over 16 MiB are never read. |
| Was a location collected? | [Flag reader](../../sekiro_tracker/event_flags.py) maps block 6 at slot offset `0x334`, block 9 at `0x4B4`, and the map, pickup, and shop blocks described under [idol flags](#idol-flags) and [scale flags](#scale-and-lapis-lazuli-flags). It reads little-endian 32-bit words with the highest bit first. Unknown blocks and data too short to hold the flag return `None`. See [beads](../../sekiro_tracker/bead_map.py) and [seeds](../../sekiro_tracker/gourd_map.py). |
| What does the character own? | [Inventory reader](../../sekiro_tracker/inventory_reader.py) uses 16-byte records across carried inventory, key items, and storage, and [finds them by save layout](#inventory-layouts). See [prosthetics](../../sekiro_tracker/prosthetic_map.py) and [held materials and texts](../../sekiro_tracker/quantity_targets.py). A material's quantity is what is held now, not what was ever collected. If the layout isn't recognized, everything here is unknown. |
| Was an achievement unlocked? | [Steam reader](../../sekiro_tracker/steam_achievements.py) associates local schema entries with account stats using English names. [Boss mappings](../../sekiro_tracker/boss_map.py) use these for bosses with an achievement, and the save for the other three. Account unlocks do not establish current-run kills. |
| Which scales and Lapis Lazuli were collected this run? | [The material map](../../sekiro_tracker/material_map.py) reads the [scale and Lapis Lazuli flags](#scale-and-lapis-lazuli-flags). |
| Which idols are found this run? | [The idol map](../../sekiro_tracker/idol_map.py) reads the [idol flags](#idol-flags) and takes route closures from the run view. |
| How long has this character played, and what can it spend? | [Stats reader](../../sekiro_tracker/stats_reader.py). See [play time, sen, and skill points](#play-time-sen-and-skill-points). |
| Which bosses are beaten this run? | [The run view](../../sekiro_tracker/playthrough.py) reads the [boss flags](#boss-flags) for the selected character. |

[Character identity and NG+ research](character-identity.md) covers account ownership, play time, checksums, and slot reuse.

## Inventory layouts

**Older game versions store the whole inventory 0x1010 bytes earlier.** The tracker used to read only the newer position, so older saves showed no prosthetic tools, no ninjutsu, and no carried goods.

A slot is a chain of sections. Each starts with a 32-byte header holding its ID, version, and size, and the next one follows its contents. The section before the inventory grew, which moves everything after it.

| Layout | Section 1002, at `0x33F8C` | Section 1003, the inventory | Carried items | Key items | Storage |
| --- | --- | --- | --- | --- | --- |
| Older | Version 105, size `0x638` | `0x345E4` | `0x8E6FC` | `0x956FC` | `0x97790` |
| Newer | Version 106, size `0x1648` | `0x355F4` | `0x8F70C` | `0x9670C` | `0x987A0` |

The reader follows the size of section 1002 to section 1003 and shifts all three lists by the difference. It checks both IDs and the size of section 1003, which is the same in both layouts. If any check fails, tools, upgrades, texts, ninjutsu, and held amounts are unknown, never zero. Event flags and stats sit before the part that moved, so they were not affected.

The three lists are read once per character and remembered until the next character is read. Every tool, text, material, and boss item is then looked up in that one result.

**Evidence** — The same 26 public snapshots, 17 in the older layout and 9 in the newer one:

- Of the 16 with more than nine hours played, the 9 that showed no tools are all in the older layout. They now show 9 or 10 tools and between 3 and 30 upgrades.
- Every result for the 9 newer snapshots is unchanged.
- No snapshot has an upgrade without its base tool or the upgrades numbered before it.
- Across 13 older snapshots that look like one playthrough, from 0.9 to 18.4 hours, the count of tools and upgrades only rises: 1, 3, 12, then 21. No tool is ever lost.
- One first playthrough has 6 Lapis Lazuli flagged. It now shows 3 held and owns an upgrade that cost 3, so the numbers match.
- The three late New Game+ snapshots from one player and the older NG+2 one all have the 10 tools and 30 upgrades.

Only the carried list counts as ownership. A separate table earlier in the slot repeats every tool, and the tracker does not use it. Which game version introduced the newer layout is not known.

## Play time, sen, and skill points

Checked on 26 public snapshots, in both layouts. Nothing here is confirmed on the owner's PC yet.

| Number | Where | Evidence | Confidence |
| --- | --- | --- | --- |
| Play time, in seconds | `0x33F80` | [Two other projects](character-identity.md) read it as seconds. The snapshots run from 0 to 99 hours, and the progress in each fits. | High |
| Sen held now | `0x344D0` | [Two](https://github.com/alfizari/Sekiro-Save-Editor/blob/b9b80e41bd94efe08cf6fc2613a6aae6e590720d/sekiro_save_editor_gui.py) [projects](https://github.com/harshit51290/Omnexa/blob/af636c058eee10a46b82c15b7793df8123ec0532/src/parsers/sekiro.rs) use it. The next number, `0x344D4`, looks like all the sen ever earned, because it is never lower and grows with play time. | High |
| Unspent skill points | Item 1200 in the inventory | [Published game data](https://github.com/soulsmods/Paramdex/blob/ff7245e524329bc3eab00036723d2bd53384cedf/SDT/Names/EquipParamGoods.txt) names it "Skill points". The sum below matches exactly in 24 of 26 snapshots. | High |

**`0x345B4` is not skill points.** The tracker used to call it that, but never showed it. Its source labels it that way too. It appears to be the XP collected toward the next point. It goes up to 20,001 in the snapshots, far more than the points anyone could hold. The sum below never uses it, so the sum doesn't confirm what it is.

**The sum behind item 1200** — `0x345A8` counts every skill point ever earned. In 24 of the 26 snapshots, points earned minus item 1200 is exactly the cost of the tree skills the character owns. The other two are 10 and 20 points over. Both characters hold the finished Dancing Dragon Mask, item 5510, whose attack upgrades cost 5 each. Those upgrades could explain both, but nobody has shown that either character bought any.

A character with no points left has no item 1200, so that is a real 0. If the inventory can't be read, the number is unknown.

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

## Bead and gourd seed flags

Each of the 40 prayer beads and 9 gourd seeds has its own flag: 6760 to 6799 for beads, and 6721 to 6729 for seeds. **Five of them were corrected from public data, and no real save has confirmed the correction yet.**

| Reward | Flag before | Flag now | What the old flag means |
| --- | --- | --- | --- |
| General Naomori Kawarada's bead | 6723 | 6760 | His gourd seed |
| General Naomori Kawarada's seed | 6760 | 6723 | His prayer bead |
| Chained Ogre's bead | 6710 | 6761 | Shinobi Medicine Rank 1 |
| Blazing Bull's bead | 6711 | 6765 | Shinobi Medicine Rank 2 |
| Armored Warrior's bead | 6715 | 6771 | Breath of Nature: Shadow |

- The randomizer's [item notes](https://github.com/thefifthmatt/SoulsRandomizers/blob/master/dists/Base/annotations.txt) name the rewards. Its [event notes](https://github.com/thefifthmatt/SoulsRandomizers/blob/master/dists/Base/events.txt) tie Kawarada's two Offering Box items to 6760 and 6723, and set 6710, 6711 and 6715 when the skill is granted.
- [SoulSplitter's list](https://github.com/FrankvdStam/SoulSplitter/wiki/Sekiro-item-pickup-flags) pairs the same drops with the same flags, without naming the items. The two may share a source.
- With the correction, both ranges are full and nothing overlaps. Before it, the beads missed exactly 6760, 6761, 6765 and 6771, and the seeds missed 6723.
- [Fandom's Offering Box prices](https://sekiro.fandom.com/wiki/Offering_Box) don't settle it. It lists Kawarada's bead and seed at 2,200 sen each, while the item notes say 2,200 for the bead and 2,400 for the seed.

Beating Kawarada sets both of his flags. The difference shows only for a character who skipped him and bought one of the two. Buying the seed should set 6723 and 71102250. Buying the bead should set 6760 and 71102270. For the other three bosses, the bead and the skill drop together, so both flags should match. Whether any of these flags clear in New Game+ is unknown.

## Item pickup flags · mostly candidates

The app uses only the [scale and Lapis Lazuli flags](#scale-and-lapis-lazuli-flags) from this group. Pickup flags such as 51000xxx follow the same layout with `n + 66`, so 51000xxx is at `0x34 + 68 * 0x500`. Area 0 is at n = 67. They clear in New Game+.

They were compared with [SoulSplitter's wiki pickup list](https://github.com/FrankvdStam/SoulSplitter/wiki/Sekiro-item-pickup-flags), counting each flag set in at least one of the 26 snapshots:

| Blocks covered | Listed IDs | Listed and set | Set but not listed |
| --- | --- | --- | --- |
| All 100 blocks: the ten that start at each of 50000, 51000, 51100, 51110, 51120, 51300, 51500, 51700, 52000, and 52500 | 806 | 706 | 110 |
| Only 50002, 50003, 50006, 51000, 51100, 51110, 51112, 51120, 51300, 51500, 51700, 52000, and 52500 | 787 | 704 | 1 |

So the layout is sound, but these blocks also hold flags the list does not name. Most of those are in the second block of each map, such as 52001 and 51701. Most entries have no item name, so each would need to be identified before use.

## Scale and Lapis Lazuli flags

**All 42 Treasure Carp Scales and all 6 Lapis Lazuli in a run have a flag that fits the public saves.** One alternative Lapis Lazuli flag has never been seen set, and nothing is confirmed on the owner's PC. [The material map](../../sekiro_tracker/material_map.py) uses them for the counts in Materials & Texts.

| Place | Scales | Flag | Seen set | Confidence |
| --- | --- | --- | --- | --- |
| Hirata Estate, behind a rock before the first bridge | 1 | 51000280 | 10 | High |
| Hirata Estate, six carp | 6 | 11000450, 11000451, 11000452, 11000453, 11000459, 11000460 | 2 to 14 | High for the set |
| Ashina Castle moat, pickup | 1 | 51110460 | 7 | High |
| Ashina Castle moat, carp | 1 | 11110652 | 9 | High |
| Senpou Temple pond, two carp | 2 | 12000690, 12000691 | 11 and 14 | High |
| Sunken Valley, lake before Riven Cave, pickup | 1 | 51700920 | 3 | High |
| Sunken Valley, same lake, two carp | 2 | 11700450, 11700451 | 6 and 3 | High for the set |
| Mibu Village, end of the river | 1 | 51500230 | 14 | High |
| Mibu Village, carp near the Water Mill | 1 | 11500562 | 2 | Medium |
| Mibu Village, Exiled Memorial Mob's shop | 2 | 71501070 and 71501071, a count | 6 | Medium |
| Mibu Village, Head Priest's drop | 5 | 50006281 | 2 | Medium |
| Mibu Manor, three pickups through the hole in the floor | 3 | 52500100, 52500120, 52500570 | 5 | High for the set |
| Feeding Grounds, the attendant's first reward | 1 | 50006250 | 3 | Medium |
| Feeding Grounds, the attendant's second reward | 3 | 50006251 | 3 | Medium |
| Fountainhead lake, sunken building | 3 | 52500440, 52500450, 52500460 | 3 | High for the set |
| Fountainhead lake, by the giant skeleton | 2 | 52500480, 52500490 | 3 | High for the set |
| Fountainhead lake, seven carp | 7 | 12500610, 12500611, 12500612, 12500621, 12500622, 12500623, 12500627 | 2 to 3 | High for the set |
| **Total** | **42** | **None missing** | | |

| Place | Lapis Lazuli | Flag | Seen set | Confidence |
| --- | --- | --- | --- | --- |
| Shichimen Warrior in Fountainhead Palace | 1 | 52500930 | 3 | High |
| Demon of Hatred | 2 | 50002040 | 2 | Medium |
| Pot Noble's shop, shared by both nobles | 2 | 72501020 and 72501021, a count | 3 | Medium |
| Reward where Harunaga's pot was, after his bait | 1 | 50006361 | 2 | Medium |
| Or the reward where Koremori's pot was, after his bait | instead | 50006366 | Never | Not confirmed |
| **Total** | **6** | **None missing if Harunaga's bait is used** | | |

"Seen set" counts the 26 snapshots. "High for the set" means the group is right, but the saves can't always show which flag belongs to which spot.

**Where the flags come from** — Community notes pair each source with a flag. They were used for facts only.

- [thefifthmatt's randomizer](https://github.com/thefifthmatt/SoulsRandomizers/blob/master/dists/Base/annotations.txt) names the item, row, and flag for every pickup, drop, and shop entry. SoulSplitter's list has the same row and flag for each pickup and drop.
- Its [event notes](https://github.com/thefifthmatt/SoulsRandomizers/blob/master/dists/Base/events.txt) give the flag set when each carp dies.
- [ArchipelagoSekiro](https://github.com/yenix4/ArchipelagoSekiro) independently lists 42 scales. It counts 5 Lapis Lazuli because it leaves out the two in the Pot Noble's shop, and lists both nobles' rewards although a run gives only one.

**Don't use 52500960 to 52500978.** Both randomizers use them for the 19 carp, but they are not set in any save. They appear to be the randomizer's own.

**Evidence**

- In all 21 first-playthrough snapshots, scales collected by flag equal scales held plus scales spent by shop flag, with no exceptions. Twelve of them have scales, from 1 up to all 42 in two snapshots. The other nine have none.
- Lapis Lazuli matches in all three first playthroughs that have any. One has all 6 flagged and holds 6. One has 3 flagged, holds none, and owns an upgrade that costs 3. The third has all 6 flagged, holds 3, and owns an upgrade that costs 3.
- An NG+4 character has none of these flags set, so they appear to start over.

**Repeat the scale check** — For each active slot with NG cycle 0:

1. Add the amounts of every flag that is set in the scale table. For the Exiled Memorial Mob, use the shop count.
2. Read the scales held: goods ID 10000 across carried inventory, key items, and storage.
3. Add the scales spent, which is each shop count below times its price.
4. The first number should equal the other two added together. Two snapshots at the full 42 give 42 = 2 held + 40 spent, and 42 = 4 held + 38 spent.

| Sold by the Pot Nobles | Count flag | Stock | Scales each |
| --- | --- | --- | --- |
| Floating Passage | 71001000 | 1 | 5 |
| Withered Red Gourd | 71001010 | 1 | 2 |
| Mask Fragment: Right | 71001020 | 1 | 7 |
| Divine Grass | 71001040 | 1 | 1 |
| Mask Fragment: Left | 72501000 | 1 | 12 |
| Lapis Lazuli | 72501020 | 2 | 6 |
| Dragon's Blood Droplet | 72501030 | 1 | 1 |

New Game+ snapshots can't be checked this way, because held scales and one-time purchases carry over. The Red Lump sold in New Game+ has no count flag. For Lapis Lazuli, compare flags with goods ID 6400 held plus the cost of the Lazulite upgrades owned.

The attendant's two rewards usually come from feeding the Great Carp Precious Bait. They can also be received when his quest ends or when he dies, so these flags show the reward was received, not that the carp was fed.

**What matching totals can't show** — Errors that cancel each other out would still give a matching total. Flags that are always set together are told apart only by the community lists. That covers the attendant's two rewards, the two pickups by the giant skeleton, the three in the sunken building, the three below Mibu Manor, and several of the Fountainhead carp.

**Weaker than the rest**

- 50006366, Koremori's reward, is never set. It comes from the notes alone.
- 50006361, 50002040, 50006281, and 11500562 are set in only two snapshots, both of which have all 42 scales. The totals show the group is right, but not which flag is which.
- 11000453, 11000459, 11000460, and five of the seven Fountainhead carp (12500610, 12500611, 12500621, 12500622, 12500627) are set in only those same two snapshots.
- The two shop counts are never seen at 1, only at 0 or 2. Reading a count of 1 relies on how other shops behave.

**Shop flags** — 7xxxxxxx flags use the same map groups with `n + 132`. Each entry counts how many were bought, in binary with the lowest bit first, so 71501070 adds 1 and 71501071 adds 2. Read this way, no shop in any snapshot sold more than its stock. Read the other way, 16 did. One-time purchases such as Floating Passage stay set in New Game+. The scale and Lapis Lazuli counts appear to start over, but no before and after pair shows it.

**Still open**

- A carp's flag records its death. If a player kills one and leaves the scale behind, the flag would probably still be set.
- The Head Priest's scales are a drop, so the same question applies.
- Koremori's reward, and everything here on the owner's PC.

**How the account total works** — For each character, the tracker takes the larger of two numbers: what the flags show was found this run, and what is held plus what was spent. It never adds them together. Then it adds up the characters.

- Scales spent come from the Pot Nobles' counts above. Lapis Lazuli spent comes from the upgrades owned: 2 for Loaded Shuriken's Lazulite upgrade (70500), 3 for Loaded Axe's (73300), 3 for Flame Vent's (72300), and 2 for Sabimaru's (75300).
- In New Game+ this is a minimum, because pickup flags clear and repeat purchases aren't counted. On the public saves the later New Game+ characters give 34 to 45 scales and 8 to 10 Lapis Lazuli. All 21 first playthroughs give exactly what their flags show.
- The [account record](../../sekiro_tracker/account_materials.py) keeps the highest total, every place found, and what was last seen in each slot. The total becomes "at least" for good when a slot's character is gone, or its amount, play time, or found places went down. The highest total is kept instead of adding a lost character's amount, so nothing is counted twice.
- **One case can't be detected.** If a character is deleted while the tracker is closed or can't save its record, and the new one in that slot already has as many, at least as much play time, and all the same places, it looks like the same character. The total is then too low without saying "at least". The same is true of characters deleted before the tracker was installed.
- The record belongs to the Steam account in the save's folder name, or the owner stored in the save if the folder isn't named after one. A folder named with any other number, such as a date, is not one. Totals that older versions saved under such a number stay in the file but are not used. The owner stored in the save must be a real Steam ID too. If neither is clear, nothing is kept, and the page warns about it and never shows an exact total.
- A carp that was killed without taking its scale is the one known way to count too high.

**How the app counts this run** — The place list and its markers use only this run's flags. Places found in earlier runs stay in the account record but aren't shown, because the record can't be complete. It adds units, not places. Either noble's reward counts as the same one. Spots whose flags can't be told apart share one line, such as the two carp in the temple pond. If a flag can't be read, its units are counted as unknown.

Places that need Fountainhead Palace, including the Head Priest's drop and everything that gives Lapis Lazuli, follow the boss view: they depend on Owl's question, and are cut off only when the save proves the Shura route. The Demon of Hatred's two open after the Divine Dragon. An opened "Good to know" line says where the total could be wrong: a carp killed without taking its scale, Koremori's reward, and purchases in New Game+.

### Check one scale or Lapis Lazuli

This needs the Windows desktop and takes one pickup.

1. Load the character, stand next to the scale or Lapis Lazuli, then quit to the main menu.
2. Run `uv run --locked python -m tools.find_offset snap before`.
3. Load the character, collect only that item, and quit to the main menu again.
4. Run `uv run --locked python -m tools.find_offset snap after`.
5. Compare the two copies: `uv run --locked python -m tools.compare_saves saves/before.sl2 saves/after.sl2`.
6. Find the flag from the tables above under "Flags turned on". Other flags change during normal play, so a few extra ones are expected.
7. Share only the flag IDs and what was collected. Never share the save copies or the path that the snapshot command prints, because both contain a Steam ID.

The most useful checks are one carp, one pickup, one scale bought from the Exiled Memorial Mob, one Lapis Lazuli bought from a Pot Noble, and Koremori's reward if a run uses his bait.

## Skills

**All 42 tree skills can be read from the save.** A learned skill is an entry in the carried inventory, stored the same way as a prosthetic tool. This was checked on 26 public snapshots from seven people, in both layouts. It is not confirmed on the owner's PC yet. The Skills page and the command below share [one list](../../sekiro_tracker/skill_map.py).

**Sources** — The IDs are in [published game data](https://github.com/soulsmods/Paramdex/blob/ff7245e524329bc3eab00036723d2bd53384cedf/SDT/Names/EquipParamWeapon.txt), which describes each effect, and in the [Sekiro Save Editor](https://github.com/alfizari/Sekiro-Save-Editor/blob/b9b80e41bd94efe08cf6fc2613a6aae6e590720d/weapons.json), which has the in-game names. The two agree on all 42. Costs and trees come from [PowerPyx](https://www.powerpyx.com/sekiro-shadows-die-twice-all-combat-styles-skills-locations/).

**Evidence**

- **The points match exactly in 24 of 26 snapshots.** `0x345A8` counts every skill point earned, and item 1200 is the points not spent yet. Earned minus unspent is exactly the cost of the skills owned in those 24. The other two spent 10 and 20 more. Both hold the finished Dancing Dragon Mask, item 5510, whose attack upgrades cost 5 points each. Those upgrades could explain the difference, but nobody has shown that those two characters bought any.
- Three snapshots own all 42 skills and have spent exactly 125 points, the published total.
- No snapshot has a skill without its tree's text, or an improved skill without the one before it.
- Spiral Cloud Passage appears in 4 snapshots, always with Floating Passage. That fits the [hidden requirement](achievement-requirements.md#skills) but doesn't prove it.

**What it can't show** — No snapshot catches the moment New Game+ starts, so it's still unknown if Empowered Mortal Draw disappears until the Mortal Blade is found again. If the inventory can't be read, every skill is unknown.

All 42 skills were seen in public saves, six of them in fewer than five. "Seen in" counts the snapshots that own the skill. Confidence is medium for those six.

| Tree | Skill | ID | Points | Seen in | Confidence |
| --- | --- | --- | --- | --- | --- |
| Shinobi Arts | Whirlwind Slash | 210000 | 1 | 22 | High |
| Shinobi Arts | Mid-air Deflection | 200100 | 1 | 20 | High |
| Shinobi Arts | A Shinobi's Karma: Body | 650000 | 2 | 19 | High |
| Shinobi Arts | Mid-air Combat Arts | 200500 | 3 | 8 | High |
| Shinobi Arts | A Shinobi's Karma: Mind | 650100 | 3 | 13 | High |
| Shinobi Arts | Breath of Life: Light | 660000 | 5 | 10 | High |
| Shinobi Arts | Mikiri Counter | 200300 | 2 | 22 | High |
| Shinobi Arts | Run and Slide | 200400 | 1 | 19 | High |
| Shinobi Arts | Suppress Presence | 620000 | 2 | 19 | High |
| Shinobi Arts | Shinobi Eyes | 660400 | 3 | 17 | High |
| Shinobi Arts | Suppress Sound | 620100 | 3 | 11 | High |
| Shinobi Arts | Vault Over | 200600 | 2 | 12 | High |
| Shinobi Arts | Shadowrush | 211000 | 6 | 6 | High |
| Prosthetic Arts | Chasing Slice | 301000 | 1 | 17 | High |
| Prosthetic Arts | Fang and Blade | 301100 | 2 | 9 | High |
| Prosthetic Arts | Mid-air Prosthetic Tool | 200200 | 3 | 9 | High |
| Prosthetic Arts | Sculptor's Karma: Blood | 650200 | 2 | 7 | High |
| Prosthetic Arts | Sculptor's Karma: Scars | 650300 | 3 | 6 | High |
| Prosthetic Arts | Projected Force | 301200 | 1 | 8 | High |
| Prosthetic Arts | Grappling Hook Attack | 200000 | 1 | 16 | High |
| Prosthetic Arts | Nightjar Slash | 310000 | 2 | 8 | High |
| Prosthetic Arts | Emma's Medicine: Potency | 640000 | 4 | 15 | High |
| Prosthetic Arts | Nightjar Slash Reversal | 310100 | 3 | 8 | High |
| Prosthetic Arts | Emma's Medicine: Aroma | 640100 | 5 | 12 | High |
| Prosthetic Arts | Living Force | 301300 | 4 | 8 | High |
| Ashina Arts | Ichimonji | 410000 | 2 | 17 | High |
| Ashina Arts | Ascending Carp | 660600 | 2 | 17 | High |
| Ashina Arts | Descending Carp | 660700 | 1 | 17 | High |
| Ashina Arts | Breath of Nature: Light | 660200 | 2 | 12 | High |
| Ashina Arts | Flowing Water | 660800 | 3 | 8 | High |
| Ashina Arts | Ichimonji: Double | 410100 | 3 | 10 | High |
| Ashina Arts | Ashina Cross | 411000 | 5 | 8 | High |
| Temple Arts | Praying Strikes | 510000 | 2 | 13 | High |
| Temple Arts | Virtuous Deed | 630000 | 3 | 7 | High |
| Temple Arts | Praying Strikes - Exorcism | 510100 | 3 | 5 | High |
| Temple Arts | Most Virtuous Deed | 630100 | 4 | 4 | Medium |
| Temple Arts | Senpou Leaping Kicks | 511000 | 3 | 4 | Medium |
| Temple Arts | Devotion | 660500 | 3 | 3 | Medium |
| Temple Arts | High Monk | 511100 | 4 | 4 | Medium |
| Mushin Arts | Shadowfall | 610100 | 6 | 3 | Medium |
| Mushin Arts | Spiral Cloud Passage | 611100 | 9 | 4 | Medium |
| Mushin Arts | Empowered Mortal Draw | 612100 | 5 | 5 | High |

Skills outside the trees are stored the same way but cost no points and don't count: Shinobi Medicine ranks 1 to 3, A Beast's Karma, Breath of Life: Shadow, Breath of Nature: Shadow, and the skills from bosses and shops.

### Check your skills

This needs the Windows desktop and about two minutes. Nothing has to be bought.

1. Load a character, look at the skill trees, then quit to the main menu.
2. Run `uv run --locked python -m tools.check_skills`.
3. Check that each tree's missing skills match the game, and read the line about the points. It says if they match exactly, could be attack upgrades, or are unexplained.

The result holds no Steam ID, so it can be shared. A character in New Game+ is the most useful one.

## Verify a candidate mapping

1. Record the game build, NG cycle, slot index, objective, and expected change. Keep identifying information private.
2. Capture a local before snapshot after returning to the main menu. Perform one action, return to the menu, then capture the after snapshot.
3. Compare snapshots with [find_offset.py](../../tools/find_offset.py) or [scan_offset.py](../../tools/scan_offset.py). Consult each script's help for arguments.
4. Repeat with an independent example and a control where the objective stays unchanged. Check persistence after reload and NG+ if relevant.
5. Record the result below or in a linked research note. Add a synthetic regression case before relying on a mapping. Keep raw saves local.

| Objective ID | Build and cycle | Evidence source | Expected vs observed | Control | Confidence | Test or next step |
| --- | --- | --- | --- | --- | --- | --- |
| Template | — | Flag, item, Steam, or manual | — | — | Candidate or verified | — |

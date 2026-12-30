# Save research

These are the current parser assumptions. Record the game version and evidence when verifying a mapping. The public README reports testing on game version 1.06.

## Where to investigate

| Question | Implementation |
| --- | --- |
| Which characters exist? | [Save reader](../../sekiro_tracker/save_reader.py) reads ten active bytes at `0xA00484`. Slots start at `0x310`, with size `0x100000` and stride `0x100010`. Deleted slots can retain data. Files too short to hold these bytes, or with an all-zero header, are rejected as incomplete. |
| Was a location collected? | [Flag reader](../../sekiro_tracker/event_flags.py) maps block 6 at slot offset `0x334`. It reads little-endian 32-bit words with the highest bit first. Unknown blocks return `None`. See [beads](../../sekiro_tracker/bead_map.py) and [seeds](../../sekiro_tracker/gourd_map.py). |
| What does the character own? | [Inventory reader](../../sekiro_tracker/inventory_reader.py) uses 16-byte records across carried inventory, key items, and storage. See [prosthetics](../../sekiro_tracker/prosthetic_map.py) and [held materials and texts](../../sekiro_tracker/quantity_targets.py). A material's quantity is what is held now, not what was ever collected. |
| Was an achievement unlocked? | [Steam reader](../../sekiro_tracker/steam_achievements.py) associates local schema entries with account stats using English names. [Boss mappings](../../sekiro_tracker/boss_map.py) combine these with manual checks. Account unlocks do not establish current-run kills. |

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

## Verify a candidate mapping

1. Record the game build, NG cycle, slot index, objective, and expected change. Keep identifying information private.
2. Capture a local before snapshot after returning to the main menu. Perform one action, return to the menu, then capture the after snapshot.
3. Compare snapshots with [find_offset.py](../../tools/find_offset.py) or [scan_offset.py](../../tools/scan_offset.py). Consult each script's help for arguments.
4. Repeat with an independent example and a control where the objective stays unchanged. Check persistence after reload and NG+ if relevant.
5. Record the result below or in a linked research note. Add a synthetic regression case before relying on a mapping. Keep raw saves local.

| Objective ID | Build and cycle | Evidence source | Expected vs observed | Control | Confidence | Test or next step |
| --- | --- | --- | --- | --- | --- | --- |
| Template | — | Flag, item, Steam, or manual | — | — | Candidate or verified | — |

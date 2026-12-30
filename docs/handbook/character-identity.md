# Character identity and NG+ research

M2.2a asks what a save can tell us about who a character is, whether a slot was reused, and when NG+ began. This page is research only. The tracker now [asks the player](architecture.md#which-character-is-it) when these signals suggest a reused slot.

**Short answer** — No source we found describes a permanent character ID. Play time, the NG+ cycle, and slot occupancy can show that something changed. They cannot prove that two saves hold the same character. All of this still needs testing on live Windows saves.

## What the evidence supports

"Reported" means other projects document it. We compared their published notes and code, and have not confirmed it with our own saves. Offsets are within slot data unless noted.

| Finding | Evidence | Status |
| --- | --- | --- |
| Occupancy is one byte per slot at file offset `0xA00484`. | Our [save reader](../../sekiro_tracker/save_reader.py) uses it. [Bonfire], [SoulsSaveManager], and [Omnexa] read the same position. | Reported, used by our parser |
| The owning account is a 64-bit value at `0x33E54`, and again in the menu block at file offset `0xA003D4`. | Our [stats reader](../../sekiro_tracker/stats_reader.py) uses the first. [Bonfire] and [ER Save Manager] report both. | Reported, first copy used by our parser |
| The NG+ cycle is at `0x33F34`. | Our stats reader takes one byte. [Sekiro Save Editor] does the same. [ER Save Manager] describes a 32-bit value there. | Reported, used by our parser |
| Play time in seconds is at `0x33F80`, with a copy in the menu block. | [ER Save Manager] and [Omnexa] agree on the slot position. [Bonfire] and ER Save Manager agree on the menu copy. | Reported, unused by our parser |
| Each slot and the menu block has an MD5 checksum in the 16 bytes before it. | [Bonfire notes] say every slot matched in the real saves they checked. SoulsSaveManager and ER Save Manager agree. | Reported, unused by our parser |
| Characters have no names in the save. | [Bonfire], from real saves. | Reported |

These sources may share earlier research, so agreement between them is weaker than independent confirmation.

## Hypotheses to test

| Hypothesis | Why it matters | What would disprove it |
| --- | --- | --- |
| Play time never decreases for one character. | A decrease would then mean slot reuse or a restored backup. | It drops during normal play or on entering NG+. |
| Play time carries into NG+, and the cycle rises by one. | This would separate NG+ from a new character. | Play time resets, or the cycle changes at another moment. |
| A new character starts with cycle 0 and play time near zero. | This makes quick slot reuse visible. | Old values survive in the reused slot. |
| Some other field in the player section stays fixed for one character and differs for another. | It could serve as an ID. | No field passes both tests. |
| Prayer bead and gourd seed flags stay set in NG+. | Decides whether collectibles belong to the character or the playthrough. | Flags clear when the new cycle starts. |

## Known ambiguity

- **A replacement can look like the same character.** If the new character has played longer than the old one had at the last read, play time still goes up.
- **A restored backup looks like a replacement.** Both reduce play time.
- **A copied character has the same history in two slots.** No field we know of separates them.
- **Changes while the tracker is closed are missed.** Watching a slot become empty only works while the app is running.

M2.2b treats these signals as a reason to ask the player. It never deletes or reassigns their data automatically. The account value is a stronger basis for separating Steam accounts, and the tracker already reads it. The checksums could also catch the half-written saves that M2.1 cannot detect. Both need approval before any production change.

## Compare two saves

The [comparison tool](../../tools/compare_saves.py) opens two files read-only and prints which signals changed. It leaves out account IDs, file paths, and save contents. Changed player fields are listed by position only, and changed event flags by ID only. The flags cover the [known layout](research.md#scale-and-lapis-lazuli-flags): blocks 0 to 9, the map groups, item pickups, and shops.

```sh
uv run --locked python -m tools.compare_saves saves/before.sl2 saves/after.sl2
```

If a checksum does not match, anything that depends on that block is reported as unknown. The reading is a hint based on the hypotheses above. "No sign of slot reuse" does not mean the character is the same.

## Live Windows checks

**Prepare**

1. Close the game. Copy the whole Sekiro save folder somewhere safe outside the repository. Steam Cloud may sync deletions, so keep this copy until every check is done.
2. Use a spare slot for anything that creates or deletes a character. Never use a character you want to keep.
3. Take each snapshot after quitting to the main menu, with a new name each time, such as `uv run --locked python -m tools.find_offset snap baseline`. Copies go to the ignored `saves` folder.
4. The snapshot command prints a path that contains your Steam ID, and the copies contain it too. Share only the comparison tool's output.

**Run**

| Check | Before and after | Expected if the hypotheses hold |
| --- | --- | --- |
| 1. Control | Compare one snapshot with itself. | Data is identical and every checksum is valid. |
| 2. Same character | Load a character, play for a timed five minutes, then quit to the menu. | Play time rises by about 300 seconds. Cycle and owner stay the same. |
| 3. Repeat | Do check 2 again after restarting the game, and once more after resting and dying. | Same as check 2. Note every player field that changed. |
| 4. Delete | Create a spare character, play two minutes, snapshot, then delete it and snapshot. | The slot becomes empty. |
| 5. Quick reuse | Create a new character in that slot, play under one minute, then compare it with the deleted one. | Play time drops and the reading is possible slot reuse. |
| 6. Slow reuse | Keep playing the new character past the deleted one's play time, then compare again. | No sign of slot reuse. This confirms the ambiguity. |
| 7. NG+ | Snapshot before the final choice, after the credits, and after starting the next journey. | The cycle rises once and play time never drops. Note which step changed it, and whether beads and seeds still show in the tracker. |
| 8. Restored backup | Compare a newer snapshot with an older one of the same character, newer first. | Possible slot reuse or restored backup. No live restore is needed. |
| 9. Second account, if available | Snapshot each account while it is signed in, then compare. | The menu owner changes. Every slot listed, including one occupied in only one save, says its owner matches its menu. |
| 10. Steam achievement data | On an account with some achievements locked, compare the tracker's Achievements section with Steam's own list. If possible, repeat on an account with few or none unlocked. | Every status matches and nothing shows Unknown. If locked achievements show Unknown, note whether Steam's file leaves out that stat, because the tracker cannot tell that apart from missing data. |

**Look for an ID** — From checks 2, 3, and 7, list the player fields that never changed. From checks 5 and 6, list the fields that did. A field on both lists is a candidate. Repeat with a second spare character before trusting it. The tool only lists fields in the player section, so finding nothing there does not rule out an ID elsewhere.

**Record** — Add the game version, check number, expected and observed result, and confidence to the [research log](research.md#verify-a-candidate-mapping). Leave out account IDs, paths, and save files.

[Bonfire]: https://github.com/aparke15/bonfire/blob/d51b850fe2aeb08740fce35e9cfad7a37fac3aa3/savecore/src/detect/sekiro.rs
[Bonfire notes]: https://github.com/aparke15/bonfire/blob/8941ec1bb9fefa92eeb3c25a6ffa46763d3d8823/docs/research/other-games-character-transfer.md
[SoulsSaveManager]: https://github.com/soarqin/SoulsSaveManager/blob/41862ed87c2cfb155cc28f6df2e21d798a32d097/src/common/sekirosave.c
[ER Save Manager]: https://github.com/Hapfel1/er-save-manager/blob/8c89319a6d9229d2d218427339c0fb5241cd66a7/docs/technical/save-format/ac6-sekiro.md
[Omnexa]: https://github.com/harshit51290/Omnexa/blob/af636c058eee10a46b82c15b7793df8123ec0532/src/parsers/sekiro.rs
[Sekiro Save Editor]: https://github.com/alfizari/Sekiro-Save-Editor/blob/b9b80e41bd94efe08cf6fc2613a6aae6e590720d/sekiro_save_editor_gui.py

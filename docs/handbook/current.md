# Current handoff

**2026-12-29 · M0, M1, and M2.1 merged · M2.2a research merged, live Windows checks pending · Six stacked PRs in review, none merged**

The owner approved the handbook, and [PR #13](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/13) merged it into main. [PR #14](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/14) merged the M1 regression tests, scoped checks, and contributor setup. At the owner's request it also removed explanatory comments and docstrings across the code, keeping only disclaimers, source credit, the save-data warning, runtime help text, and formatter directives. [PR #12](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/12) was closed unmerged and its dashboard branch was deleted. The original interface remains. Future design work starts fresh.

[PR #15](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/15) merged M2.1 and fixed [H01 and H02](issues.md). Reading state no longer deletes custom names. The watcher retries failed or incomplete reads and keeps the last valid snapshot until a read succeeds.

The owner approved M2.2a only, which is research. [PR #16](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/16) merged [what is known about character identity and NG+](character-identity.md) and a read-only tool that compares two saves. No permanent character ID was found. The tracker's behavior is unchanged. The findings come from other projects' published research and have not been confirmed on a real save.

[PR #17](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/17) merged the last handbook refresh. On 2026-12-29 the owner decided that the tracker should [show what Steam doesn't](decisions.md), while every achievement stays listed and marks itself complete from Steam.

The owner then approved one piece of M3, the full achievement list. It is on the `feature/achievement-list` branch, awaiting review. All 34 achievements come from a [built-in catalog](research.md#achievement-catalog), so the list stays when Steam's files are missing or damaged. Steam supplies only the status: complete, not yet, or unknown. Missing Steam values show as unknown, never as not yet. "Hide collected items" does not affect this list. After a Steam account switch, the list can briefly mix two accounts, as recorded in [H03](issues.md). The owner also approved [correcting the guidance](decisions.md) that the research found wrong. The rest of M3 is not approved.

The owner asked for a run of PRs that need no game or Windows desktop, to review later. Nothing is merged without the owner. Each builds on the one before, so merge them in this order.

| Order | PR | Branch | What it does |
| --- | --- | --- | --- |
| 1 | [#18](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/18) | `feature/achievement-list` | Always lists all 34 achievements |
| 2 | [#19](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/19) | `fix/reliable-edits` | Protects simultaneous and failed edits |
| 3 | [#21](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/21) | `chore/windows-build` | Builds and smoke-tests the exe, aligns versions |
| 4 | [#22](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/22) | `research/m3-achievement-requirements` | Handbook only |
| 5 | [#23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23) | `fix/guidance-corrections` | Corrects boss, ending, and material guidance |
| 6 | [#24](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/24) | `feature/playthrough-bosses` | Reads bosses from the save and adds the current run's boss list |

`fix/reliable-edits` fixes [H05 and H06](issues.md): simultaneous edits no longer overwrite each other, and a failed edit shows a message and puts the control back. Damaged files are reported instead of replaced.

`chore/windows-build` sets every version to 1.1.0, fixing [H07](issues.md), and [builds and smoke-tests the exe](../../CONTRIBUTING.md#windows-builds-and-releases) on GitHub's Windows runner for each pull request. A pushed version tag would also create a draft release. No tag has been pushed, so that path is untested.

`research/m3-achievement-requirements` records [what every achievement needs](achievement-requirements.md), what can lock it out, and 12 discrepancies in the app. It comes from guides and wikis, not from the game. It changes no code. Its remaining follow-up cards need the owner's approval.

`fix/guidance-corrections` fixes [H04](issues.md) and 11 of those discrepancies. Whether the Shura route needs the Mortal Blade is left for a live check. Materials show only what is held, and route warnings give details when opened. Existing ending ticks are kept, but the new steps start open, so an ending that was fully ticked is no longer complete.

`feature/playthrough-bosses` reads the [boss flags](research.md#boss-flags) from the save. The three bosses that were ticked by hand are now automatic. The old `boss_state.json` stays on disk but is no longer read, so a boss ticked there shows as not yet beaten if no current character has beaten it. A new list shows the selected character's current run. The flags are confirmed on public saves from seven people, not yet on the owner's PC.

**Next step** — Review the six PRs in the order above and choose among the remaining [proposed follow-up cards](achievement-requirements.md#proposed-follow-up-cards). Then check the list on Windows against a real Steam cache (check 10), and check the run's bosses against the owner's own characters. Also schedule the [live Windows checks](character-identity.md#live-windows-checks) with the owner. Neither has been run. Use a fresh clone on the Windows desktop, because main's history was rewritten on 2026-12-29 at the owner's request. Do not merge branches created before then. M2.2b, M2.2c, and M2.3 on the [roadmap](roadmap.md) still need approval. M2.2b should wait for those results. Until slot ownership is defined, a character created in a reused slot shows the previous character's custom name.

## What players have today

| Area | What the code currently measures |
| --- | --- |
| Collectibles | 40 prayer bead and 9 gourd seed locations have flag IDs. Gameplay verification is incomplete. |
| Prosthetics | Ownership of 10 base tools and counts of mapped upgrades |
| Materials and abilities | Lapis Lazuli and scales held now, which fall when spent, plus possession checks for texts and ninjutsu |
| Achievements | All 34 are always listed with account-wide status from Steam. Three also show the selected character's beads, seeds, or base tools. |
| Bosses | Steam account achievements, plus three bosses read from the save, with warnings for those that can be missed |
| Current run | Which main bosses the selected character has beaten, what is up next, and what a story choice closed |
| Endings | Four manual requirement lists shared across saves, each with a warning |
| Guidance | Video links attached to individual entries |

The requirements behind the other achievements are researched but not tracked. Skill tracking, route planning, and progress-aware advice remain future work. The public README has stale status notes about gourd seeds and distribution. Its rewrite is deferred.

## Verification boundary

The [PR checks](../../CONTRIBUTING.md) passed on macOS with Python 3.12 and Node 22. All 147 tests passed on the run boss branch, including boss flags, both routes, New Game+, and missing, damaged, and mismatched Steam data and overlapping edits. The list was also viewed in a browser with synthetic state at wide and narrow widths, and failed edits were simulated there for each control. Opened warnings and the run's boss list were checked across refreshes, in both themes, and at 390 px. The suite uses synthetic bytes, temporary state, and mocked updates. The achievement list has not been tested on live Windows or with real Steam files. Gameplay accuracy, live Windows and Steam cache behavior, NG+ transitions, the packaged app with a real save, and packaged updates still need testing.

# Current handoff

**2026-12-29 · M0, M1, and M2.1 merged · M2.2a research merged, live Windows checks pending · Main at `90e7a7f`**

The owner approved the handbook, and [PR #13](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/13) merged it into main. [PR #14](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/14) merged the M1 regression tests, scoped checks, and contributor setup. At the owner's request it also removed explanatory comments and docstrings across the code, keeping only disclaimers, source credit, the save-data warning, runtime help text, and formatter directives. [PR #12](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/12) was closed unmerged and its dashboard branch was deleted. The original interface remains. Future design work starts fresh.

[PR #15](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/15) merged M2.1 and fixed [H01 and H02](issues.md). Reading state no longer deletes custom names. The watcher retries failed or incomplete reads and keeps the last valid snapshot until a read succeeds.

The owner approved M2.2a only, which is research. [PR #16](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/16) merged [what is known about character identity and NG+](character-identity.md) and a read-only tool that compares two saves. No permanent character ID was found. The tracker's behavior is unchanged. The findings come from other projects' published research and have not been confirmed on a real save.

**Next step** — Schedule the [live Windows checks](character-identity.md#live-windows-checks) with the owner. None have been run. Use a fresh clone on the Windows desktop, because main's history was rewritten on 2026-12-29 at the owner's request. Do not merge branches created before then. M2.2b, M2.2c, and M2.3 on the [roadmap](roadmap.md) still need approval. M2.2b should wait for those results. Until slot ownership is defined, a character created in a reused slot shows the previous character's custom name.

## What players have today

| Area | What the code currently measures |
| --- | --- |
| Collectibles | 40 prayer bead and 9 gourd seed locations have flag IDs. Gameplay verification is incomplete. |
| Prosthetics | Ownership of 10 base tools and counts of mapped upgrades |
| Materials and abilities | Held quantities for Lapis Lazuli and scales, plus possession checks for texts and ninjutsu |
| Bosses | Steam account achievements and manual checks for selected bosses |
| Endings | Four manual requirement lists shared across saves |
| Guidance | Video links attached to individual entries |

Full achievement coverage, skill tracking, route planning, and progress-aware advice remain future work. The public README has stale status notes about gourd seeds and distribution. Its rewrite is deferred.

## Verification boundary

The [PR checks](../../CONTRIBUTING.md) passed in a clean macOS checkout with Python 3.12 and Node 22. All 44 tests passed, including regressions for H01 and H02 and synthetic coverage of the comparison tool. The suite uses synthetic bytes, temporary state, and mocked updates. Hosted CI also passed on PR #16. Gameplay accuracy, live Windows and Steam cache behavior, NG+ transitions, and packaged updates still need testing.

# Current handoff

**2026-12-28 · M1 complete locally · Application baseline `1a08525` on main**

The owner approved the handbook. [PR #12](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/12) was closed unmerged and its dashboard branch was deleted. The original interface remains. Future design work starts fresh.

**Next decision** — Review [M2](roadmap.md) with the owner. No later milestone has been approved. [H01](issues.md) remains open and has a strict expected failure in the API suite.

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

The [PR checks](../../CONTRIBUTING.md) passed in a clean macOS checkout with Python 3.12 and Node 22. Five tests passed and H01 failed as expected. The suite uses synthetic bytes, temporary API state, and mocked updates. Hosted CI has yet to run. Gameplay accuracy, live Windows and Steam cache behavior, NG+ transitions, and packaged updates still need testing.

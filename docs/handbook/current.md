# Current handoff

**2026-12-28 · M0 complete · Application baseline `1a08525` on main**

The owner approved the handbook. [PR #12](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/12) was closed unmerged and its dashboard branch was deleted. The original interface remains. Future design work starts fresh.

**Next decision** — Review [M1](roadmap.md) with the owner. The suggested first change is a small regression suite using synthetic saves, plus automatic checks on pull requests. The [slot-name loss case](issues.md) is a useful first regression. No later milestone has been approved.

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

The initial audit passed the mocked updater script and JavaScript syntax check. A zero-filled synthetic slot produced 40 bead and 9 seed rows with mapped flags. A temporary Flask test reproduced slot-name deletion. These checks do not establish gameplay accuracy. Live Windows, Steam cache, NG+ transitions, and packaged update behavior still need testing.

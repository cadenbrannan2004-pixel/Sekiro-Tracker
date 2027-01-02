# Current handoff

**2027-01-01 · Everything for v2.0.0 is in `dev` · [#47](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/47) to `main` waits for the owner**

## Where things stand

| What | State |
| --- | --- |
| `main` | The latest release is v1.0.0. `main` also has the dashboard and everything up to [#32](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/32). |
| `dev` | Everything for v2.0.0, through [#43](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/43) to [#46](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/46). |
| [#47](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/47) | The release PR from `dev` to `main`. Only the owner merges it. Nothing is tagged or published. |
| [#48](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/48) | Shorter, plainer text in the app. Open for the owner to look over. |
| Save messages | Says when the save is [missing or can't be read](issues.md), adds README screenshots, and refreshes this page. Open for the owner to look over. |

The newest merges into `dev`:

| PR | What it does |
| --- | --- |
| [#43](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/43) | Adds the [Farming page](farming.md), clearer scales and Lapis Lazuli, and [endings that lock once Steam has them](decisions.md#accepted-direction--2027-01-01). |
| [#44](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/44) | Keeps backup folder totals with the right Steam account. |
| [#45](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/45) | Stops the Endings page from jumping when a step is ticked, and keeps keyboard focus in view. |
| [#46](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/46) | Writes down the [PR rule](decisions.md#accepted-direction--2027-01-01): short, with screenshots or tables. |

Earlier work is on the [roadmap](roadmap.md), fixes are in the [issue register](issues.md), and choices are in the [decision log](decisions.md).

## Next step

The owner looks over the two open PRs and [#47](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/47). Before v2.0.0 is published, test the newest `dev` build on Windows with the game. No results are recorded yet.

- Run the [live Windows checks](character-identity.md#live-windows-checks). Checks 4 to 8 matter most, because the tracker uses falling play time to notice a reused slot. Check 10 covers the achievement list with real Steam data.
- Compare the run's bosses and idols with the owner's own characters, and [check a few scales or Lapis Lazuli](research.md#check-one-scale-or-lapis-lazuli).
- Play a few videos, open a "See pictures" link, and save in the game while the tracker is open to see that no warning flashes.
- [Try the update button](releasing.md#try-the-update-button-before-publishing). v1.0.0 has no updater, so its players must download v2.0.0 by hand.

Every branch starts from `dev` and its PR goes to `dev`. [How it works](releasing.md#branches). The project is run from the owner's Mac, with [three chats](README.md#project-workflow). Use a fresh clone on the Windows desktop, because history was rewritten on 2026-12-29 at the owner's request. Do not merge branches created before then. The other [follow-up cards](achievement-requirements.md#proposed-follow-up-cards), the rest of M3, the rest of M2.2c, and the rest of M2.3 still need approval.

## What players have today

| Area | What the code currently measures |
| --- | --- |
| Collectibles | 40 prayer bead and 9 gourd seed locations have flag IDs. Gameplay verification is incomplete. [Five were corrected](research.md#bead-and-gourd-seed-flags) from public data. |
| Prosthetics | Ownership of 10 base tools and counts of mapped upgrades |
| Materials and abilities | Lapis Lazuli and scales held now, which fall when spent, plus possession checks for texts and ninjutsu. Also how many scales and Lapis Lazuli the whole account has collected, and which places this run has found. |
| Achievements | All 34 are always listed with account-wide status from Steam. Three also show the selected character's beads, seeds, or base tools. |
| Bosses | Steam account achievements, plus three bosses read from the save, with warnings for those that can be missed |
| Current run | Which main bosses the selected character has beaten, what is up next, and what a story choice closed. Also which of the 55 idols they have found in each area, with the missing ones named. |
| Endings | Four manual requirement lists for each character, each with a warning. An ending Steam has is [completed and locked](decisions.md#accepted-direction--2027-01-01) for the whole account. |
| Guidance | Video links attached to individual entries, and [wiki picture links](guide-links.md) for some |

The requirements behind the other achievements are researched but not tracked. Skill tracking, route planning, and progress-aware advice remain future work.

## Verification boundary

The [PR checks](../../CONTRIBUTING.md) pass on macOS, and the Windows build passes its smoke test on GitHub. They use made-up saves, temporary files, and faked updates. The pages were checked in Chrome in both themes, at wide and narrow sizes.

Still untested: the packaged app with a real save, real Steam files, New Game+ while the tracker is open, a real update and rollback, a contrast theme, a screen reader, and the tips and routes in the game.

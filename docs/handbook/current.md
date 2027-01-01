# Current handoff

**2027-01-01 · Everything for v2.0.0 but the Farming page is in `dev` · Next is the Windows test with the game**

The owner approved the handbook, and [PR #13](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/13) merged it into main. [PR #14](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/14) merged the M1 regression tests, scoped checks, and contributor setup. At the owner's request it also removed explanatory comments and docstrings across the code, keeping only disclaimers, source credit, the save-data warning, runtime help text, and formatter directives. [PR #12](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/12) was closed unmerged and its dashboard branch was deleted. The dashboard merged in #31 is separate work.

[PR #15](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/15) merged M2.1 and fixed [H01 and H02](issues.md). Reading state no longer deletes custom names. The watcher retries failed or incomplete reads and keeps the last valid snapshot until a read succeeds.

The owner approved M2.2a only, which is research. [PR #16](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/16) merged [what is known about character identity and NG+](character-identity.md) and a read-only tool that compares two saves. No permanent character ID was found. The tracker's behavior is unchanged. The findings come from other projects' published research and have not been confirmed on a real save.

[PR #17](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/17) merged the last handbook refresh. On 2026-12-29 the owner decided that the tracker should [show what Steam doesn't](decisions.md), while every achievement stays listed and marks itself complete from Steam.

These PRs are also in main.

| PR | What it does |
| --- | --- |
| [#18](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/18) | Always lists all 34 achievements from a [built-in catalog](research.md#achievement-catalog). Steam supplies only the status, and missing values show as unknown. After a Steam account switch the list can briefly mix two accounts, as recorded in [H03](issues.md). |
| [#19](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/19) | Fixes [H05 and H06](issues.md). Simultaneous edits no longer overwrite each other, a failed edit shows a message and puts the control back, and damaged files are reported instead of replaced. |
| [#21](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/21) | Fixes [H07](issues.md) by setting every version to the same number (1.1.0 then, 2.0.0 since [2026-12-30](decisions.md#accepted-direction--2026-12-30)), and [builds and smoke-tests the exe](releasing.md#windows-builds-and-releases) for each pull request. A pushed version tag would also create a draft release. No tag has been pushed since, so that path is untested. |
| [#22](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/22) | Records [what every achievement needs](achievement-requirements.md) and what can lock it out. It comes from guides and wikis, not from the game. |
| [#23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23) | Fixes [H04](issues.md) and corrects the boss, ending, and material guidance. Existing ending ticks are kept, but new steps start open, so an ending that was fully ticked is no longer complete. |
| [#24](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/24) | Reads every main boss from the save and shows the selected character's current run. The old `boss_state.json` stays on disk but is no longer read. |
| [#25](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/25) | Shows the idols found in each area of the current run. The [idol flags](research.md#idol-flags) are confirmed on public saves from seven people, not yet on the owner's PC. |
| [#26](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/26) | Records [a flag for every scale and Lapis Lazuli](research.md#scale-and-lapis-lazuli-flags). |
| [#27](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/27) | Uses those flags to show the scales and Lapis Lazuli found this run. |
| [#28](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/28) | Fixes [H08](issues.md). Saves from older game versions showed no tools. |
| [#29](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/29) | Makes the scale and Lapis Lazuli totals [account-wide](decisions.md). |
| [#31](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/31) | Gives the tracker [a sidebar the player can hide and a page for each category](decisions.md#accepted-direction--2026-12-30), with This Run as the home page. The app starts in the light theme, and the petals are gone. |
| [#32](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/32) | Removes an unused 7.5 MB GIF and the hidden custom background. The built exe went from 21.6 MB to 14.2 MB. |

**For v2.0.0, not in `main` yet** — The owner approved these on 2026-12-30. Nothing has been tagged or published. None of it has been tested on Windows with the game.

| PR | What it does |
| --- | --- |
| [#34](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/34) | Prepares the README, the handbook, and version 2.0.0 for the [release](releasing.md#windows-builds-and-releases). |
| [#35](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/35) | Keeps names and ending ticks with [each account and character](architecture.md#which-character-is-it), and asks when a slot looks reused. |
| [#36](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/36) | Says when the app is out of date, with [a message and a button to check](decisions.md#accepted-direction--2026-12-30), and makes updates recoverable. It was checked in a browser with a faked release. A real download, restart, and rollback still need Windows. |
| [#37](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/37) | Welcomes outside contributors with [a new guide](../../CONTRIBUTING.md) and issue and PR templates. GitHub shows the templates only once they reach `main`. |
| [#38](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/38) | Rewrites the tips after a [check against several guides](tips.md), and splits the bell from the Owl (Father) step. |
| [#39](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/39) | Adds [videos and "See pictures" links](guide-links.md) for idols, ending steps, the story choice, bosses, and materials. The owner [confirmed the five videos](guide-links.md#checked-by-the-owner) that needed a second look. |
| [#40](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/40) | Corrects [five bead and seed flags](research.md#bead-and-gourd-seed-flags). Not confirmed on a real save. |
| [#41](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/41) | Credits every creator and source in the README, with [every video and license](credits.md), and adds a Licenses link in Settings. Also stops the keyboard focus from getting stuck after a video when the next box can't be used. On a PC without Microsoft's WebView2 Runtime, the window now says what to install. |
| [#42](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/42) | Adds the missing notices for code inside pywebview and click to the Licenses page. The build now fails if a bundled script names an owner the page doesn't cover. |

The project is run from the owner's Mac, with [three chats](README.md#project-workflow).

**New branch flow** — Every branch now starts from `dev` and its PR goes to `dev`. [How it works](releasing.md#branches).

**In progress** — A [Farming page](decisions.md#accepted-direction--2026-12-31) on `feature/farming-guides`. The [routes](farming.md), videos, icons, `/api/farming`, and the page are done. The routes passed review, but nobody has tried them in the game. The same branch makes [scales and Lapis Lazuli easier to read](decisions.md#accepted-direction--2027-01-01), limits their place list to the current run, and links what can't be farmed to where it is found. It also [locks an ending once Steam has it](decisions.md#accepted-direction--2027-01-01). Those parts were checked in Chrome on Windows with synthetic state, in both themes, at 1280x860 and 480x860. They still need a look in the app with the owner's save and real Steam achievements. [PR #43](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/43) to `dev` is open and must not be merged yet. It stays out of `dev` until the owner reports the Windows test below.

**Next step** — The Windows build from [#41](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/41) is the owner's final test build. It covers the merged changes through #41, so it has neither #42 nor the open [#43](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/43). Test it on Windows with the game before `dev` goes to `main`. v1.0.0 has no updater, so its players must download v2.0.0 by hand. The update button can be [tried without publishing](releasing.md#try-the-update-button-before-publishing). In the same visit, play a few videos from their start times and open a "See pictures" link. Also run the [live Windows checks](character-identity.md#live-windows-checks), check the achievement list against a real Steam cache (check 10), check the run's bosses and idols against the owner's own characters, and [check a few scales or Lapis Lazuli](research.md#check-one-scale-or-lapis-lazuli). No results are recorded yet. The character mix-up fix was built before those results exist. It relies on play time going down only when a slot is reused or a backup is restored, so checks 4 to 8 matter most. If play time drops in normal play or in New Game+, the tracker would ask when it shouldn't, but it would lose nothing.

Use a fresh clone on the Windows desktop, because main's history was rewritten on 2026-12-29 at the owner's request. Do not merge branches created before then. The other [follow-up cards](achievement-requirements.md#proposed-follow-up-cards), the rest of M3, the rest of M2.2c, and the rest of M2.3 still need approval.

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

The [PR checks](../../CONTRIBUTING.md) passed on macOS with Python 3.12 and Node 22. All 468 tests passed with the dashboard, including the account record, both save layouts, every scale and Lapis Lazuli flag, every idol flag, boss flags, both routes, New Game+, and missing, damaged, and mismatched Steam data and overlapping edits. The list was also viewed in a browser with synthetic state at wide and narrow widths, and failed edits were simulated there for each control. Opened warnings, the run's boss list, and opened areas were checked across refreshes, in both themes, and at 390 px. On 2026-12-30 the dashboard was checked in Chrome with synthetic state, in both themes, at 1280x860, 480x860, and 480x400. That covered every page, keyboard use, refreshes, videos, hidden sections, the saved sidebar and theme choices, and missing or unreadable data. It has not been opened in the Windows app, with a real contrast theme, or with a screen reader. For v2.0.0, all 686 tests passed with the video links, the credits, and the licenses page, and the links, tips, and failed-update steps were checked in Chrome in both themes at 1280x860 and 480x400. The suite uses synthetic bytes, temporary state, and mocked updates. The achievement list has not been tested on live Windows or with real Steam files. Gameplay accuracy, live Windows and Steam cache behavior, NG+ transitions, the packaged app with a real save, and packaged updates still need testing.

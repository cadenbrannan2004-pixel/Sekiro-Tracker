# Milestone roadmap

M0, M1, M2.1, M2.2a, the first piece of M3, the M3 guidance corrections, the M3 run boss list, the M3 areas and idols, the M3 scale and Lapis Lazuli tracking, the M5 dashboard redesign, M2.2b, the checklist part of M2.2c, a review of the in-app tips, prototypes for visuals, and v2.0.0 release prep have been approved. The order below is a recommendation. Each card describes an outcome the owner can review independently.

## M0 · Project handbook — Complete

- [x] Give new chats a starting point and a current handoff.
- [x] Record the product direction, architecture, research, and audit findings.
- [x] Separate decisions from proposed milestones and document how to update them.

## M1 · Development standards — Complete

- [x] Add synthetic save fixtures, parser tests, and a temporary-directory API test. Include the existing updater checks.
- [x] Adopt scoped Ruff formatting and linting, basic Pyright checks, and Node syntax validation.
- [x] Run checks on pull requests and document [local setup and contributions](../../CONTRIBUTING.md), and [versioning](releasing.md#versioning).

**Done when** a clean checkout can run the same checks as CI without a personal save or Steam account.

## M2 · Reliable progress — M2.2a live checks pending, M2.2b in dev

- [x] M2.1 · Save reliability. Fix name loss and incomplete reads (H01 and H02). Merged in [PR #15](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/15).
- [ ] M2.2a · Research [character identity, slot reuse, and NG+ detection](character-identity.md). Research and comparison tool merged in [PR #16](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/16). [Live Windows checks](character-identity.md#live-windows-checks) are pending.
- [x] M2.2b · Merged into `dev` in [PR #35](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/35), not yet tested on Windows. Separate accounts and characters, including deleted characters and reused slots.
- [ ] M2.2c · The checklist part was approved on 2026-12-30, and is in `dev` with M2.2b. It copies existing checklists without losing them. Ticks [stay in New Game+](decisions.md#accepted-direction--2026-12-30). Defining playthrough ownership for anything else is still proposed.
- [x] Say when the save is missing or can't be read (H13). Approved on [2027-01-01](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #49](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/49).
- [ ] M2.3 · H04 to H07 are fixed and merged, in [PR #19](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/19), [PR #21](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/21), and [PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23). Addressing the remaining findings in the [issue register](issues.md) is proposed.

**Done when** regression tests cover interrupted reads, slot reuse, account switches, concurrent updates, and NG+ behavior.

## M3 · Achievement coverage — Approved pieces merged, rest proposed

- [x] List every achievement with its account-wide Steam status, and show the selected character's beads, seeds, and base tools where they match an achievement. Merged in [PR #18](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/18). Live Windows and Steam behavior is untested.
- [x] Map the hidden requirements behind every Steam achievement, including pieces, missables, and prerequisites. [Written research](achievement-requirements.md) merged in [PR #22](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/22), with sources and confidence for each. Nothing in it has been checked in the game. Its remaining follow-up cards are proposals.
- [x] Correct the boss notes, ending steps, material counts, and route warnings that the research found wrong. Merged in [PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23). Warnings are fixed text and do not read the save.
- [x] Read every main boss from the save, and show the selected character's current run in its own list. Merged in [PR #24](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/24). The [boss flags](research.md#boss-flags) are confirmed on public saves, not yet on the owner's PC.
- [x] Show the idols found in each area in the current run, with the missing ones named. Merged in [PR #25](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/25). The [idol flags](research.md#idol-flags) have the same limits as the boss flags.
- [x] Find the flags for Treasure Carp Scales and Lapis Lazuli. Merged in [PR #26](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/26). [Every source has a flag](research.md#scale-and-lapis-lazuli-flags) that fits the public saves.
- [x] Show how many scales and Lapis Lazuli were collected this run, and where the rest are. Merged in [PR #27](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/27). Not yet confirmed on the owner's PC.
- [x] Read tools, ninjutsu, and held goods from saves made by older game versions ([H08](issues.md)). Merged in [PR #28](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/28).
- [x] Make scale and Lapis Lazuli progress [account-wide](decisions.md), so it never drops in a new run. Merged in [PR #29](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/29). Not yet confirmed on the owner's PC.
- [ ] Proposed. Show missing-piece details for the remaining achievements from the selected character's save, as set out in the [accepted direction](decisions.md).
- [x] Show learned skills by tree on a Skills page. [Approved on 2027-01-01](decisions.md). Merged into `dev` in [PR #61](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/61). It must not be released until it is [checked on the owner's own save](research.md#check-your-skills).
- [ ] Proposed. Investigate upgrade paths, minibosses, and ending prerequisites using the [research protocol](research.md).

**Done when** every achievement has a verified tracking method or a clearly labeled fallback. Unavailable evidence must remain distinguishable from incomplete progress.

## M4 · Guides and resources — Tip review and farming in dev, rest proposed

- [x] Review every tip in the app against several wikis, with [verdicts and sources](tips.md). Merged into `dev` in [PR #38](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/38).
- [x] [Easier scale and Lapis Lazuli cards](decisions.md#accepted-direction--2027-01-01), and links from Farming to what can't be farmed. Merged into `dev` in [PR #43](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/43).
- [x] Farming routes for sen, skill XP, and the upgrade materials that can be farmed, in early, mid, and late game, plus where to find the rest. [Approved on 2026-12-31](decisions.md#accepted-direction--2026-12-31). Merged into `dev` in [PR #43](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/43). Nobody has tried the [routes](farming.md) in the game for this project.
- [ ] Pilot one owner-written boss strategy and one gear location.
- [ ] Connect each guide to stable objective IDs, prerequisites, spoiler information, and optional timestamped video links.

**Done when** the owner can publish a new guide without changing the save parser or UI code.

## M5 · Companion interface — Dashboard merged, approved settings in dev, design test proposed

- [x] A [dashboard with a sidebar the player can hide](decisions.md#accepted-direction--2026-12-30), one page per category with its guides, and the current run as the home page. Merged in [PR #31](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/31).
- [x] Approved on 2027-01-01. Let the player [reorder the sidebar pages](decisions.md#accepted-direction--2026-12-30) in Settings. Merged into `dev` in [PR #62](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/62). Background images and GIFs, accent colors, moving cards, and character pictures were turned down.
- [x] Add [videos and "See pictures" links](guide-links.md) for idols, ending steps, the story choice, bosses, and materials. Merged into `dev` in [PR #39](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/39).
- [x] Approved on 2027-01-01. [Pick the save file](decisions.md#accepted-direction--2027-01-01) instead of typing its location. Merged into `dev` in [PR #63](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/63).
- [x] Shorter, plainer text in the app. Approved on [2027-01-01](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #48](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/48).
- [x] Text size in Settings, from small to extra large. Merged into `dev` in [PR #57](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/57).
- [x] Approved on 2027-01-01. A message when something new is saved, with an optional sound. Merged into `dev` in [PR #58](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/58).
- [x] Approved on 2027-01-01. [Hide spoilers](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #65](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/65).
- [x] Approved on 2027-01-01. Choose the page the tracker opens on. Merged into `dev` in [PR #59](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/59).
- [x] Approved on 2027-01-01. A compact view. Merged into `dev` in [PR #60](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/60).
- [x] Approved on 2027-01-01. [Back up and restore](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #64](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/64).
- Window transparency was [declined](decisions.md#accepted-direction--2027-01-01) on 2027-01-01. It won't be built.
- [ ] Proposed. Try the [design scenario](decisions.md#proposed-design-test) with a player in the Windows app.
- [x] A "Keep on top" setting, and a window that remembers its size and position. Approved on [2027-01-01](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #51](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/51).
- [x] Play time, sen, and unspent skill points on This Run. Approved on [2027-01-01](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #52](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/52).
- [x] One search box for beads, gourd seeds, idols, and bosses. Approved on [2027-01-01](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #56](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/56).
- [x] Faster save reading with the same results. Approved on [2027-01-01](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #53](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/53).
- [x] Research [how the 42 skills show up in a save](research.md#skills). Approved on [2027-01-01](decisions.md#accepted-direction--2027-01-01). Merged into `dev` in [PR #54](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/54).

**Done when** a player can locate a missing item, use its guide, and confirm collection from that item's page, in a full or compact window.

## M6 · Playthrough planning — Proposed

- [ ] Connect remaining objectives to prerequisites, mutually exclusive routes, and NG+ opportunities.
- [ ] Offer spoiler-aware warnings and explain why a next step is suggested.

**Done when** verified playthrough examples produce useful recommendations and uncertain state never triggers a definitive lockout warning.

## M7 · Distribution — v2.0.0 release prep started, rest proposed

- [ ] Automate a tagged Windows build with a consistent version and release notes. Merged in [PR #21](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/21). Pull requests build and smoke-test the exe. The tag path, which creates a draft release, has not been run.
- [ ] Approved on 2026-12-30. Prepare v2.0.0. Correct the public README without changing the owner's voice, and check the [release steps](releasing.md#windows-builds-and-releases). [PR #47](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/47) brings `dev` to `main`. Merging it, tagging, and publishing wait for the owner.
- [x] Warn players on an old version, with an update button and a way to check by hand. Merged into `dev` in [PR #36](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/36). A real update still needs Windows.
- [ ] Proposed. Test clean installation, updates, failure recovery, and preservation of user data.

**Done when** a release can be built from a clean checkout and passes a documented Windows smoke test.

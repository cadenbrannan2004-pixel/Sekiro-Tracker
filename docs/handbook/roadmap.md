# Milestone roadmap

M0, M1, M2.1, M2.2a, the first piece of M3, the M3 guidance corrections, and the M3 run boss list have been approved. The order below is a recommendation. Each card describes an outcome the owner can review independently.

## M0 · Project handbook — Complete

- [x] Give new chats a starting point and a current handoff.
- [x] Record the product direction, architecture, research, and audit findings.
- [x] Separate decisions from proposed milestones and document how to update them.

## M1 · Development standards — Complete

- [x] Add synthetic save fixtures, parser tests, and a temporary-directory API test. Include the existing updater checks.
- [x] Adopt scoped Ruff formatting and linting, basic Pyright checks, and Node syntax validation.
- [x] Run checks on pull requests and document [local setup, contributions, and versioning](../../CONTRIBUTING.md).

**Done when** a clean checkout can run the same checks as CI without a personal save or Steam account.

## M2 · Reliable progress — M2.2a live checks pending

- [x] M2.1 · Save reliability. Fix name loss and incomplete reads (H01 and H02). Merged in [PR #15](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/15).
- [ ] M2.2a · Research [character identity, slot reuse, and NG+ detection](character-identity.md). Research and comparison tool merged in [PR #16](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/16). [Live Windows checks](character-identity.md#live-windows-checks) are pending.
- [ ] M2.2b · Proposed. Separate accounts and characters, including deleted characters and reused slots.
- [ ] M2.2c · Proposed. Define playthrough ownership and migrate existing checklists without losing them.
- [ ] M2.3 · H05 and H06 are fixed and in review. H04 is fixed and in review with M3, and H07 with M7. Addressing the remaining findings in the [issue register](issues.md) is proposed.

**Done when** regression tests cover interrupted reads, slot reuse, account switches, concurrent updates, and NG+ behavior.

## M3 · Achievement coverage — List, research, and corrections in review, rest proposed

- [ ] Approved. List every achievement with its account-wide Steam status, and show the selected character's beads, seeds, and base tools where they match an achievement. Built and in review. Live Windows and Steam behavior is untested.
- [ ] Map the hidden requirements behind every Steam achievement, including pieces, missables, and prerequisites. [Written research](achievement-requirements.md) is in review, with sources and confidence for each. Nothing in it has been checked in the game. Its remaining follow-up cards are proposals.
- [ ] Approved. Correct the boss notes, ending steps, material counts, and route warnings that the research found wrong. In review in [PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23). Warnings are fixed text and do not read the save.
- [ ] Approved. Read every main boss from the save, and show the selected character's current run in its own list. Built and in review in [PR #24](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/24). The [boss flags](research.md#boss-flags) are confirmed on public saves, not yet on the owner's PC.
- [ ] Proposed. Show missing-piece details for the remaining achievements from the selected character's save, as set out in the [accepted direction](decisions.md).
- [ ] Proposed. Investigate skills, upgrade paths, minibosses, and ending prerequisites using the [research protocol](research.md).

**Done when** every achievement has a verified tracking method or a clearly labeled fallback. Unavailable evidence must remain distinguishable from incomplete progress.

## M4 · Guides and resources — Proposed

- [ ] Pilot one owner-written boss strategy, one gear location, and one farming route.
- [ ] Connect each guide to stable objective IDs, prerequisites, spoiler information, and optional timestamped video links.

**Done when** the owner can publish a new guide without changing the save parser or UI code.

## M5 · Companion interface — Proposed

- [ ] Review mockups against the [design scenario](decisions.md). Include a compact window and keyboard navigation.
- [ ] Implement the chosen flow for finding missing objectives and opening help in context.

**Done when** a player can locate a missing item, use its guide, and confirm collection without navigating a series of category tabs.

## M6 · Playthrough planning — Proposed

- [ ] Connect remaining objectives to prerequisites, mutually exclusive routes, and NG+ opportunities.
- [ ] Offer spoiler-aware warnings and explain why a next step is suggested.

**Done when** verified playthrough examples produce useful recommendations and uncertain state never triggers a definitive lockout warning.

## M7 · Distribution — First piece in review, rest proposed

- [ ] Automate a tagged Windows build with a consistent version and release notes. In review. Pull requests build and smoke-test the exe. The tag path, which creates a draft release, has not been run.
- [ ] Proposed. Test clean installation, updates, failure recovery, and preservation of user data. Refresh the public README.

**Done when** a release can be built from a clean checkout and passes a documented Windows smoke test.

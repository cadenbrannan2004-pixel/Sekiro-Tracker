# Product direction and decisions

## Accepted direction · 2026-12-28

**A companion for play.** A player should be able to find a missing objective, see how to get it, then return to the game. The previous redesign required too much navigation. Start fresh and avoid separate tabs for each collectible, dense statistics, and large decorative panels.

**100% achievement guidance.** Bring tracking, gear acquisition, farming routes, boss videos, and the owner's written tips together. Show help at the point where the player needs it. Preserve the existing read-only relationship with game saves.

**Repository handbook.** Keep project knowledge in versioned Markdown so contributors and new coding chats share the same context. M0 covers development context only.

## Proposed design test

Imagine a player missing one gourd seed. Can they find the location, read directions from the nearest idol, open a timestamped video if needed, and see the pickup reflected after the next save? Use this scenario to compare mockups before committing to a layout.

## Owner choices still open

- Should optional completionist goals be tracked separately from Steam achievements?
- Which checklist steps should reset in NG+? Which should follow the character?
- How much should the app reveal about spoilers and missable objectives by default?
- Would the owner prefer authoring guides in Markdown or a structured editor?
- Should roadmap cards stay here or also appear in GitHub Projects?

The frontend framework, storage migration, platform expansion, and any in-app AI features remain undecided.

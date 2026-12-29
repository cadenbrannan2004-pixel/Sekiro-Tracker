# Issue register

Findings from the initial audit. H01 and H02 were reproduced in automated tests. The remaining findings come from source inspection. IDs here are local references.

| ID | Finding and evidence | Suggested verification for a fix |
| --- | --- | --- |
| H03 | [Storage scopes](architecture.md) allow names and ending checks to carry across unrelated saves. A cached snapshot can be paired with the newly selected account. Until the next save read, the Achievements section can show one account's unlocks beside another account's character counts. | Switch accounts with matching slot numbers and simulate slot reuse. Verify the agreed migration and reset rules. See the [identity research](character-identity.md). |
| H04 | [Quantity targets](../../sekiro_tracker/quantity_targets.py) compare current holdings against fixed thresholds. Spending can reverse an apparent milestone. | Spend materials on a mapped upgrade. Show inventory separately from upgrade completion. |
| H05 | [JSON writes](../../sekiro_tracker/__init__.py) share one temporary path per file. Threaded requests can overwrite each other's edits. | Submit simultaneous checklist edits and verify both survive reload. |
| H06 | [Frontend](../../web/app.js) ignores some failed writes. | Simulate a rejected edit and verify the player sees the failure and can retry. |
| H07 | [Package metadata](../../pyproject.toml) says 0.1.0 while the [updater](../../sekiro_tracker/updater.py) says 1.1.0. | Compare package, executable, and tag versions during release checks. |

## Fixed

[PR #15](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/15) fixed both findings and tests them with synthetic data. Live Windows behavior is unverified.

| ID | Fix | Verification |
| --- | --- | --- |
| H01 | [State reads](../../sekiro_tracker/server.py) return saved names without pruning or writing. | A name survives a snapshot that omits its slot, and GET performs no writes. |
| H02 | The [watcher](../../sekiro_tracker/tracker.py) marks a save as processed only after writing its snapshot. The [save reader](../../sekiro_tracker/save_reader.py) rejects short files and blank headers. | Truncated, blank, locked, missing, and mid-write saves keep the previous snapshot and are retried, including when the timestamp is unchanged. A save that vanishes during automatic discovery is also retried. Report and snapshot write failures behave the same way. |

## Maintenance backlog

- Profile repeated inventory scans before changing the parser.
- Separate frontend API calls, state, rendering, and video playback as the interface evolves.
- Document packaged release steps. Reconcile the public README with tested coverage.
- Review old experimental branches for unique work before considering cleanup.

# Issue register

Open findings from the initial audit. Only H01 was reproduced in an isolated API test. The remaining findings come from source inspection. IDs here are local references.

| ID | Finding and evidence | Suggested verification for a fix |
| --- | --- | --- |
| H01 | [State reads](../../sekiro_tracker/server.py) prune names for absent slots. With a saved name for slot 0 and an empty snapshot, GET returned 200 and rewrote the names file to an empty object. | Simulate an omitted slot and restore it. The name survives and GET performs no writes. |
| H02 | [Watcher](../../sekiro_tracker/tracker.py) records modification time before parsing succeeds. A failed read can remain stale until the next save. [Short files](../../sekiro_tracker/save_reader.py) also trigger a heuristic slot scan. | Fail once, then return valid bytes with the same timestamp. Retry successfully and retain the previous valid snapshot while waiting. |
| H03 | [Storage scopes](architecture.md) allow names and ending checks to carry across unrelated saves. A cached snapshot can be paired with the newly selected account. | Switch accounts with matching slot numbers and simulate slot reuse. Verify the agreed migration and reset rules. |
| H04 | [Quantity targets](../../sekiro_tracker/quantity_targets.py) compare current holdings against fixed thresholds. Spending can reverse an apparent milestone. | Spend materials on a mapped upgrade. Show inventory separately from upgrade completion. |
| H05 | [JSON writes](../../sekiro_tracker/__init__.py) share one temporary path per file. Threaded requests can overwrite each other's edits. | Submit simultaneous checklist edits and verify both survive reload. |
| H06 | [Frontend](../../web/app.js) ignores some failed writes. | Simulate a rejected edit and verify the player sees the failure and can retry. |
| H07 | [Package metadata](../../pyproject.toml) says 0.1.0 while the [updater](../../sekiro_tracker/updater.py) says 1.1.0. | Compare package, executable, and tag versions during release checks. |

## Maintenance backlog

- Profile repeated inventory scans before changing the parser.
- Separate frontend API calls, state, rendering, and video playback as the interface evolves.
- Document development setup and release steps. Reconcile the public README with tested coverage.
- Review old experimental branches for unique work before considering cleanup.

# Issue register

Findings from the initial audit. H01, H02, and H05 were reproduced in automated tests. The remaining findings come from source inspection. IDs here are local references.

| ID | Finding and evidence | Suggested verification for a fix |
| --- | --- | --- |
| H03 | [Storage scopes](architecture.md) allow names and ending checks to carry across unrelated saves. A cached snapshot can be paired with the newly selected account. Until the next save read, the Achievements section can show one account's unlocks beside another account's character counts. The three bosses read from the save can briefly come from the old account in the same way. | Switch accounts with matching slot numbers and simulate slot reuse. Verify the agreed migration and reset rules. See the [identity research](character-identity.md). |

## Fixed

[PR #15](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/15) fixed H01 and H02. [PR #19](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/19) fixed H05 and H06, [PR #21](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/21) fixed H07, and [PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23) fixed H04. All are merged. The H01, H02, H04, H05, and H06 fixes were tested with synthetic data. Live Windows behavior is unverified.

| ID | Fix | Verification |
| --- | --- | --- |
| H01 | [State reads](../../sekiro_tracker/server.py) return saved names without pruning or writing. | A name survives a snapshot that omits its slot, and GET performs no writes. |
| H02 | The [watcher](../../sekiro_tracker/tracker.py) marks a save as processed only after writing its snapshot. The [save reader](../../sekiro_tracker/save_reader.py) rejects short files and blank headers. | Truncated, blank, locked, missing, and mid-write saves keep the previous snapshot and are retried, including when the timestamp is unchanged. A save that vanishes during automatic discovery is also retried. Report and snapshot write failures behave the same way. |
| H04 | [Lapis Lazuli and Treasure Carp Scales](../../sekiro_tracker/quantity_targets.py) are shown as amounts held now, with text saying the number drops when they are spent. The held amounts have no target, bar, or completion, and the watcher's log no longer counts them. Any material without a check mark is treated the same way. Total spent is not tracked. The count found this run was added later and is separate. | Held amounts never report completion at any quantity, and spending changes only the held number. |
| H05 | [Reads and writes of the tracker's own files](../../sekiro_tracker/__init__.py) share one lock within the app, and each edit holds it from load to save. A failed write keeps the previous file and removes its temporary file. A damaged or unreadable file is reported and left alone, never replaced. Reset all settings recovers a damaged settings file. The other files have no in-app recovery. Two copies of the app running at once are not covered. | Overlapping HTTP requests to the endings, names, and settings endpoints both survive. A reset during an edit is not undone. These tests fail when the lock is removed. Damaged and locked files stay unchanged for every endpoint, and a reset recovers damaged settings. |
| H06 | The [page](../../web/app.js) sends edits one at a time. If one fails, it shows a message until the player dismisses it, retries successfully, or another edit fails, and puts the control back to its saved value. The save path field keeps the typed text and names the location still in use. An edit with no answer after 10 seconds is reported as unconfirmed, and the page then shows what the tracker actually has. | Checked in a browser with simulated failures: error responses, lost connections, and timed-out edits that were lost, saved, or saved late, typing during a save, a state poll while the message is showing, and a successful retry. There is no automated frontend test. |
| H08 | Saves from older game versions showed no prosthetic tools, ninjutsu, or carried goods, because their [inventory starts earlier](research.md#inventory-layouts). The [inventory reader](../../sekiro_tracker/inventory_reader.py) now finds it from the save's own section sizes. If it can't, those items show as unknown instead of missing. The [page](../../web/app.js) counts what is done, left, and unknown separately, and marks an item as new only after it was seen missing. In review in [PR #28](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/28). | Synthetic saves in both layouts, and damaged or unfamiliar ones. On 26 public snapshots, 9 characters gained their tools, and every result in the newer layout stayed the same. In a browser, 12 beaten and 3 unreadable bosses show as 12 of 15 with 3 unknown, and tools that become readable again are not marked new. Not checked on the owner's PC. |
| H07 | Package metadata, the lockfile, and the [updater](../../sekiro_tracker/updater.py) all say 1.1.0, the next unreleased version. | [The version check](../../tools/check_version.py) fails when any of them differ, and also compares the tag in a release build. The Windows smoke test confirms the built exe reports the same version. |

## Maintenance backlog

- Profile repeated inventory scans before changing the parser.
- Separate frontend API calls, state, rendering, and video playback as the interface evolves.
- Reconcile the public README with tested coverage.
- Review old experimental branches for unique work before considering cleanup.

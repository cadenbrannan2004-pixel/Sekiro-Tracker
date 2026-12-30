# Architecture

The current target is Windows with Steam. The source uses Python 3.12+, Flask, pywebview, and plain HTML, CSS, and JavaScript. Dependencies live in [pyproject.toml](../../pyproject.toml) and the uv lockfile.

## Follow a save change

1. [SekiroApp.py](../../SekiroApp.py) starts the watcher and a threaded local server on a dynamically assigned loopback port. A desktop webview opens the local page.
2. [tracker.py](../../sekiro_tracker/tracker.py) checks the configured path, modification time, and size. It retries any failed save discovery or incomplete read on the next poll and keeps the previous snapshot until every active slot is read. [save_reader.py](../../sekiro_tracker/save_reader.py) prefers the signed-in account during automatic discovery and falls back to the most recently modified save.
3. For each active slot, [achievements.py](../../sekiro_tracker/achievements.py) builds the collectible, prosthetic, quantity, [collected material](../../sekiro_tracker/material_map.py), [current run](../../sekiro_tracker/playthrough.py), and [areas and idols](../../sekiro_tracker/idol_map.py) report. The watcher adds character stats, updates the [account record](../../sekiro_tracker/account_materials.py) for scales and Lapis Lazuli, and writes the snapshot.
4. [server.py](../../sekiro_tracker/server.py) serves the snapshot through `GET /api/state`, adding names, the full achievement list from the [built-in catalog](../../sekiro_tracker/achievement_catalog.py), and account boss progress from [Steam's local cache](../../sekiro_tracker/steam_achievements.py) and the snapshot's boss kills. Endings have a separate endpoint.
5. [app.js](../../web/app.js) polls for state, renders the selected slot, and sends edits to Flask. [index.html](../../web/index.html) holds one `data-page` block per category, and [style.css](../../web/style.css) defines the layout. The address hash, such as `#/beads`, picks the page. Every refresh updates all pages but never changes which one is open. The save age in the header also changes only on a refresh, so it follows the frequency chosen in Settings.

The sidebar choice is a normal setting. The server writes it into the first HTML it sends, like the theme, so nothing flashes on load. Without a saved theme the page is light, and the window behind it starts in the same color. The video player sits outside the pages, because a refresh rebuilds the lists and would restart it. The page positions it over a gap below the item and handles Tab so that keyboard order matches.

## Where state lives

Source runs use the repository root. The packaged executable redirects persistent files to `%APPDATA%\SekiroTracker` and loads bundled web assets from the extraction directory.

| File | Current scope |
| --- | --- |
| `achievement_state.json` | Latest generated snapshot with slots from one save |
| `account_materials.json` | Highest scale and Lapis Lazuli totals, and every place found, per Steam account. Neither is ever lowered. It also holds what was last seen in each slot, to notice a deleted or replaced character. |
| `account_materials.backup.json` | Full copy of the account record, written right after it. On each read the two are joined and the higher counts win, so a crash between the writes or an older file loses nothing. A missing file is restored from the other. A damaged one is left alone. |
| `slot_names.json` | Slot number across all saves |
| `boss_state.json` | Old manual checks per Steam account. No longer read or written, and left on disk. |
| `ending_state.json` | Shared requirement IDs |
| `settings.json` | Application preferences and optional save path |

Each file is written to a temporary `.tmp` file first. Git ignores both, because some hold Steam IDs. The local server only serves files from the `web` folder, and `/api/state` includes the totals but not the account they belong to.

The [updater](../../sekiro_tracker/updater.py) checks GitHub releases in packaged builds, verifies the asset digest, replaces the executable, and launches the replacement. [The Windows workflow](../../.github/workflows/windows.yml) builds the executable.

## Quick checks from the repository root

Follow the [contributor setup](../../CONTRIBUTING.md) and run `uv run --locked python -m tools.check`. For a desktop smoke test on Windows, use `uv run --locked python SekiroApp.py`. The connection diagnostic reads a real local save and is unsuitable for unattended CI.

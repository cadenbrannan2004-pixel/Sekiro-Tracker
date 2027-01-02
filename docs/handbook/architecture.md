# Architecture

The current target is Windows with Steam. The source uses Python 3.12+, Flask, pywebview, and plain HTML, CSS, and JavaScript. Dependencies live in [pyproject.toml](../../pyproject.toml) and the uv lockfile.

## Follow a save change

1. [SekiroApp.py](../../SekiroApp.py) starts the watcher and a threaded local server on a dynamically assigned loopback port. A desktop webview opens the local page.
2. [tracker.py](../../sekiro_tracker/tracker.py) checks the configured path, modification time, and size. It retries any failed save discovery or incomplete read on the next poll and keeps the previous snapshot until every active slot is read. After three failed reads in a row it reports the save as missing or unreadable, until the next good read. [save_reader.py](../../sekiro_tracker/save_reader.py) prefers the signed-in account during automatic discovery and falls back to the most recently modified save.
3. For each active slot, [achievements.py](../../sekiro_tracker/achievements.py) builds the collectible, prosthetic, quantity, [collected material](../../sekiro_tracker/material_map.py), [current run](../../sekiro_tracker/playthrough.py), and [areas and idols](../../sekiro_tracker/idol_map.py) report. The watcher adds character stats, updates the [account record](../../sekiro_tracker/account_materials.py) for scales and Lapis Lazuli and the [character record](../../sekiro_tracker/characters.py) for names and ending ticks, and writes the snapshot. The snapshot notes which save file and account it came from. `/api/state` leaves out both, and the Steam ID in each slot. `/api/settings` does send the save's location, because Settings shows it.
4. [server.py](../../sekiro_tracker/server.py) serves the snapshot through `GET /api/state`, adding names, the full achievement list from the [built-in catalog](../../sekiro_tracker/achievement_catalog.py), and account boss progress from [Steam's local cache](../../sekiro_tracker/steam_achievements.py) and the snapshot's boss kills. If the snapshot came from another save file than the one in use now, it sends a waiting state with no characters instead. It always answers, and `save_problem` says if the save is missing or unreadable. If the save disappears, the last progress stays only if this session last read that exact save. For an automatically found save, the active Steam account must also be unknown or own it. Without a save, every edit is refused and `can_edit` turns the page's controls off. A damaged snapshot says to restart, because the first read after a start writes a new one. The ending steps have a separate endpoint, and their ticks come with the state. So does `endings_completed`, the endings whose [achievement](../../sekiro_tracker/endings.py) Steam has. The page shows those ticked and locked, and the server refuses edits to them. This is never written to `characters.json`. `GET /api/farming` sends the [farming routes](farming.md) and a list of every scale and Lapis Lazuli place, which never change with the save, so the page loads them once and redraws them only when the player picks another item or route. A stage can carry a `warning` with a `summary` and a `detail`, which shows as one closed line with that stage's routes.
5. [app.js](../../web/app.js) polls for state through [poll.js](../../web/poll.js), which starts a read only after the last one finished and throws away any read that began before an edit. It renders the selected slot, and sends edits to Flask. [index.html](../../web/index.html) holds one `data-page` block per category, and [style.css](../../web/style.css) defines the layout. The wording of the scale and Lapis Lazuli counts is in [material_text.js](../../web/material_text.js), so [it can be tested](../../tools/test_material_text.js). The address hash, such as `#/beads`, picks the page. One such as `#/materials/lapis-lazuli` also opens that item, moves focus to it, and highlights it briefly. It stays in view until the save's state and the farming data have both arrived, unless the player scrolls, clicks, or types first. Until a state arrives, the page lists the places without counts or markers. Every refresh updates all pages but never changes which one is open. The save age in the header also changes only on a refresh, so it follows the frequency chosen in Settings.

The sidebar choice is a normal setting. The server writes it into the first HTML it sends, like the theme, so nothing flashes on load. Without a saved theme the page is light, and the window behind it starts in the same color. The video player sits outside the pages, because a refresh rebuilds the lists and would restart it. The page positions it over a gap below the item and handles Tab so that keyboard order matches. The Farming page has its own video inside the page instead, because it isn't rebuilt on a refresh. The video is added when that page opens and removed when the player leaves it or picks another item or route, so YouTube isn't contacted from other pages. Search on This Run filters the lists the page already has, so it needs no request of its own. The newer [video and picture links](guide-links.md) are in [links.js](../../web/links.js), keyed by stable IDs. The app window sends links that open a new window to the normal browser, which is pywebview's default.

**The window opens where it was closed.** [app_window.py](../../sekiro_tracker/app_window.py) saves the size and position when the window closes, and uses them only if at least half of the window, and half of its title bar, would show across all the screens together. Otherwise the window opens at its normal size in the center of the main screen. On a smaller screen it starts at the top left, so the title bar stays in reach. On Windows the app works out the center itself, because pywebview asks for it too late and Windows picks a new spot each time. If the screen can't be measured, the window still opens at its normal size, and pywebview places it. A minimized window reopens at its last normal size. Windows also reopens it maximized, but only once it is on screen. Opened maximized, it would forget its normal size. A crash or an update closes the app without saving the window's place, so the last normal close is used. A Mac window closed in full screen keeps the place saved before that. Keep on top changes on the window's own thread on Windows, because changing it from the server's thread could freeze the app.

The window needs Microsoft's WebView2 Runtime. Without it, or without .NET Framework 4.6.2, pywebview falls back to the old Internet Explorer engine, which can't run the page's scripts. That engine ignores `nomodule`, so the first script in [index.html](../../web/index.html) sends it to [webview2.html](../../web/webview2.html), which says what to install. WebView2 skips the script. Keep both to plain markup and very old JavaScript. The Windows workflow opens the page in the old engine with [test_old_engine.py](../../tools/test_old_engine.py). It forces that engine, so a PC that really has no WebView2 is still untested.

The save picker is in [save_picker.py](../../sekiro_tracker/save_picker.py). It waits for the player on its own thread, and the page asks every 400 ms if it has closed, so nothing else has to wait. On Windows it opens on the window's own thread, because Windows file pickers need that. It stays in front of a window that is kept on top.

[pickups.js](../../web/pickups.js) compares two reads of the same character to find what is new, and remembers what each character already had while the app is open. New Game+ counts as a new start. If the sound is on when the app starts, Windows lets the page play it without a click. Otherwise the click that turns it on is enough. The Mac window already allows it.

[spoilers.js](../../web/spoilers.js) works out what the selected character has reached and holds the words that give away each boss, area and ending. Any text with such a word is covered until that thing is reached or clicked. New text needs no extra step unless it uses a new name for one of them.

## Where state lives

Source runs use the repository root. The packaged executable redirects persistent files to `%APPDATA%\SekiroTracker` and loads bundled web assets from the extraction directory.

| File | Current scope |
| --- | --- |
| `achievement_state.json` | Latest generated snapshot with slots from one save. It has a format number, and the page waits for a new read when the number is different. Raise `SNAPSHOT_FORMAT` in [tracker.py](../../sekiro_tracker/tracker.py) when the meaning of saved results changes, such as a corrected flag. |
| `account_materials.json` | Highest scale and Lapis Lazuli totals, and every place found, per Steam account. Neither is ever lowered. It also holds what was last seen in each slot, to notice a deleted or replaced character. |
| `account_materials.backup.json` | Full copy of the account record, written right after it. On each read the two are joined and the higher counts win, so a crash between the writes or an older file loses nothing. A missing file is restored from the other. A damaged one is left alone. |
| `characters.json` | Name, ending ticks, and last play time per Steam account and slot. It also holds earlier names and ticks that a "new character" answer set aside. |
| `slot_names.json` | Old names by slot number. Copied once into `characters.json`, then left on disk so v1.0.0 still works. |
| `boss_state.json` | Old manual checks per Steam account. No longer read or written, and left on disk. |
| `ending_state.json` | Old ending ticks shared by every save. Copied once in the same way. |
| `settings.json` | Application preferences, optional save path, and the window's last size and position |
| `before_restore.json` | The four files a restore replaces, as they were just before it. Undo restore puts them back and deletes this file. [backup.py](../../sekiro_tracker/backup.py) writes it. |
| `restore_in_progress.json` | The same copy while a restore or an undo is running. See [restoring a backup](#restoring-a-backup). |
| `damaged_restore_copy_*.json` | A copy that failed its check. Kept, never read. |
| `tracker.lock` | Empty. The first open copy of the app holds a lock on it. |

### Which character is it

A save has no [character ID](character-identity.md), so the tracker asks when a slot looks reused.

- **It asks when** the slot was seen empty, or its play time went down, and the slot has a name or ticks to lose. Until the player answers, the page shows no name or ticks for it and accepts no edits. "Same" keeps everything. "New" starts blank and sets the old name and ticks aside. Settings can swap them with the most recent ones set aside, and [older ones are kept but not offered](issues.md#known-limits).
- **It can't tell** when the replacement has already played longer than the old character and was made while the tracker was closed. The old name and ticks stay on it. The player can clear them by hand.
- **Edits name their character.** Each character has a random ID that changes when the tracker asks and when the player answers. An edit or answer with an older ID is refused, so a slow click can't land on another character or account.
- **The account** is the save folder's Steam ID, or the owner stored in the save when the folder isn't one. Names, ticks, Steam achievements, account bosses, and locked endings all use that same account. Until the current save has been read, only the folder is used for Steam. If neither is clear, the page says so, saves nothing, and locks nothing.

**The first read after the update** copies the old files in one write, so a crash leaves either nothing or all of it. Old names go to the slots of that save's account. A name for an empty slot is kept, and the tracker asks before using it. Old ticks are copied to every character in the save, and a message says so until it is dismissed.

**The old files belong to one account.** The first read that has a known account and at least one character marks those characters as the owners of the old files that exist then, in the same write as the copy and even if a file is damaged. A damaged file is reported and left alone. The tracker tries it again at every check, without waiting for a new game save, and the mark stays until the file has been read. If the file goes missing, the tracker says nothing and keeps waiting. A slot that looks reused is not asked about when an unread file is all its character has. The mark is set aside. Once the file is read, Settings offers what it holds, unless a later character in that slot was [set aside after it](issues.md#known-limits). Once it is repaired, it goes only to the marked characters, never to another account or to a new character in the same slot. A name the player has typed or a step they have ticked or unticked is kept.

**One old step became two.** "Father's Bell Charm and Owl (Father)" was one tick, saved as `purification_owl_father`. The bell now has its own step, `purification_bell_charm`. A record without a version number is from before the split, so the bell starts with the old step's tick. Ticks from the old shared file are split the same way as they are copied in. The first check after the update saves the split record with a version in one write, even if the game save hasn't changed. If that write fails, the old record stays as it was and the next check tries again. After that the two steps are separate, so unticking one never brings it back.

**A record from a newer version is left alone.** If the version number is higher than the app knows, the page says so, shows no names or ticks, and saves nothing to that file. A record with no version at all is the old format. Any other version, even an empty one, counts as damage and is left alone too.

**The file is checked again right before each write.** The tracker writes only when it has something to change and the file still holds what it read. If something else changed it, an edit is refused with a message, and the next check or the player's retry starts from the new contents. **Known gap:** another process can still write in the moment between that check and the replace, and its change would be lost. Nothing locks the file between processes.

A read without characters doesn't claim anything, because there is nobody to give the data to. The review suggested claiming on any known read. That could give the names to an account with no characters and leave the player's real one without them, while waiting loses nothing.

**One check covers reading and editing.** The page shows characters, and accepts edits, answers, and a dismissed message, only when the last snapshot came from the save in use now. If the save changed or can't be found, nothing from the old one is shown and edits are refused.

**Controls belong to a character, not a slot.** Name boxes, answer buttons, the undo button, and ending checkboxes carry the character's ID. When the character behind one changes, the control and any unsaved text are removed and focus moves to the page heading. The next key press can't change someone else.

Each file is written to a temporary `.tmp` file first. Git ignores both, because some hold Steam IDs. The local server only serves files from the `web` folder, and `/api/state` includes the totals but not the account they belong to.

### Restoring a backup

**One file is both the copy and the marker.** A restore writes the current data to `restore_in_progress.json` and waits until it is on the disk. It then replaces the four files and renames the copy to `before_restore.json`. An undo renames that file back to `restore_in_progress.json`, puts the old data back, and deletes it. The copy is never gone while the files are mixed.

**If something fails,** the old data is put back at once. If that fails too, the file stays. While it exists the tracker shows no names or ticks, writes none of its data and makes no backup. The app puts the old data back the next time it opens, before it reads anything.

**The copy has a checksum** over all four files, and over which of them were missing. If it doesn't match, the copy is never used. At the next start it is renamed to `damaged_restore_copy_*.json` and kept, the tracker carries on with the data that is there, and it says so once.

**Only the first copy of the app can back up, restore or undo.** It holds a lock on `tracker.lock` for as long as it runs. The system lets go of the lock when the app closes or crashes. Another copy leaves an unfinished restore alone and says "The tracker is already open. Use that window." It tries the lock again each time, so the copy started by an update takes over once the old one closes. If the folder can't be locked at all, it says so instead.

**A click never carries on past another copy's crashed restore.** If taking the lock finds one, the old data is put back and the click stops there. The page says so and reloads. For Undo restore, putting the data back is the undo, so the older undo copy stays. If the crashed restore's copy is damaged, the click only shows that message.

**Each recovery has a number.** The page gets it when it loads, and sends it with every back up, choose, restore and undo. The tracker refuses an older number, so a page from before a recovery can't change anything until it has reloaded. Each check for new progress also returns the number, and the page reloads when it differs. Showing a message never changes what is allowed.

**Totals under a folder number stay on the PC.** Older versions saved some totals under a folder's number, such as a date, instead of a Steam account. A backup leaves them out, a restore keeps them, and a backup file that has one is refused.

**Characters keep their random ID in a backup.** When the slot has the same ID, the names and ticks come back without a question. Any other character gets the Same or New question. "Same" uses the backup and sets aside what the slot had. "New" keeps what the slot had and sets the backup's aside. A slot used since the backup was made, and not in it, is left alone.

**A backup is never written over a game save.** The tracker compares the files themselves, so another name or a link to the save is noticed. It also refuses any file that starts like a Sekiro save, and its own folder. It checks again right before it replaces a file.

**Known gap:** a second copy can still save a name, tick or setting while the first one restores, and one of the two changes can be lost.

The [updater](../../sekiro_tracker/updater.py) asks GitHub for the latest release in packaged builds, when the app opens, every four hours while it stays open, and when the player presses **Check for updates**. The app asks at most once a minute after a check that worked. The request says nothing about the player. The answer is one of four: up to date, update available, couldn't check, or running from source. An automatic check that fails stays quiet.

The release is treated as untrusted. Only a plain `vMAJOR.MINOR.PATCH` tag, a SHA-256 checksum, and this repository's own download address for that tag are accepted, and anything else counts as a failed check. The page never gets the download address. Choosing **Update now** names the version shown, and only one update can run at a time. No check can change it once it has started. Drafts and pre-releases are refused.

**How an update is installed**

- An OS lock on `SekiroTracker.exe.lock`, beside the exe, covers installing and cleaning up. A second copy of the app is told an update is already running. Windows frees the lock if the app dies. The empty file stays.
- Each download gets its own name. It stops at 200 MB or 15 minutes, and its checksum is read back from the disk before anything is replaced.
- The running exe is renamed to `.old` and the new one takes its name. Windows can't replace a running exe in one step, so for a moment there is no exe with the normal name. If the PC loses power exactly then, renaming `SekiroTracker.exe.old` back fixes it. Any copy still running also repairs it at its next update or cleanup.
- If the new version can't start, or closes within three seconds, the app tries to put the old one back. That can fail too, for example while antivirus holds a file. The backup is then kept, updates stop until the app is reopened, and the page shows the steps to fix it by hand in place of the update buttons.
- A new version that stays open but never shows a window isn't noticed. Its `.old` file is kept, and the player follows the [README steps](../../README.md#download-and-run): end it in Task Manager, move it aside, and rename `.old` back or download again. Progress is in `%APPDATA%\SekiroTracker`, which an update never touches.
- `.old` is deleted only by the new version, once its window has loaded. A copy that is no longer the exe on disk refuses to update. The file may have changed because an update worked or because one failed, so the message sends the player to a failed update's steps first.
- Redirects must stay on HTTPS. The host isn't checked, because GitHub has [moved its download host before](https://github.com/lleontor705/cortex-ia/pull/98) and a fixed list could block every later update. The checksum decides what is installed.

Text size zooms the whole page. Width rules for cards are written in `em`, because Mac and Windows measure `px` differently on a zoomed page. The narrow layout starts at 900 pixels times the text size.

**Only the app's own page can change anything.** Every request must name `127.0.0.1` or `localhost`. Every edit and install must also be JSON, come from the page's own address, and carry a random token made at each launch. A web page in the player's browser has none of these. Other pages can't show the tracker in a frame. That doesn't affect YouTube videos inside the tracker. [The Windows workflow](../../.github/workflows/windows.yml) builds the executable.

## Quick checks from the repository root

Follow the [contributor setup](../../CONTRIBUTING.md) and run `uv run --locked python -m tools.check`. For a desktop smoke test on Windows, use `uv run --locked python SekiroApp.py`. The connection diagnostic reads a real local save and is unsuitable for unattended CI.

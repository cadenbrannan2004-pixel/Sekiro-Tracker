# Sekiro Tracker

> If something looks wrong, please [open an issue](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/issues).
 
A Python tool that reads Sekiro: Shadows Die Twice's save file directly and automatically tracks progress toward 100% completion(prayer beads, gourd seeds, prosthetic tools, bosses, achievements, and key resources (lapis and carp scales)), plus a manual checklist for the endings.

Built as a personal project!

## What it does

Sekiro doesn't have a built-in completion tracker, and many collectibles (like Prayer Beads and gourd seeds) share a single stackable item type in-game, making it impossible to tell which of the 40 locations you've actually visited just by checking your inventory. This tool solves that by reading the save file's event flags.

## Download and run
 
1. Go to the [latest release](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/releases/latest) and download `SekiroTracker.exe`.
2. Double-click `SekiroTracker.exe`. You can keep it anywhere (Downloads, Desktop, etc.).
3. Play the game. The dashboard updates every time Sekiro saves (resting at an idol, picking things up, quitting to the menu).
**To close it:** close the window.

**Updates:** when a new version is released, the app tells you you're on an old version and shows an **Update now** button at the top of every page. It downloads the new exe, checks it against GitHub's checksum, and restarts itself. Your progress is kept. You can see **What's new** first, or press **Later** to hide it until the next time you open the app. Want to look yourself? Press **Check for updates** in the sidebar! If you're still on v1.0.0, that version doesn't have the button, so download the new exe yourself this one time!

**If an update goes wrong:** the app tries to put the old version back by itself, but that can fail too. If the app is gone, or you open it and no window shows up:

1. Close every open Sekiro Tracker. If there's no window to close, press Ctrl+Shift+Esc and end every `SekiroTracker` in Task Manager.
2. Go to the folder you keep the app in. Windows hides the ends of file names, so turn on **File name extensions** in File Explorer's **View** menu (on Windows 11 it's under **View**, then **Show**).
3. Make sure `SekiroTracker.exe.old` is there before you move anything! If you renamed the app, these files use your name for it instead.
4. If there's a `SekiroTracker.exe`, move it to another folder.
5. Rename `SekiroTracker.exe.old` to `SekiroTracker.exe` and open it.

No `.old` file, or it still won't open? Download the [latest release](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/releases/latest) again and use that. If that one won't open either, grab an earlier one from the [releases page](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/releases).

Your checklists and settings are saved in `%APPDATA%\SekiroTracker`, so moving or replacing the exe never loses your progress.
 
### "Windows protected your PC"
 
The app isn't code-signed, so Windows SmartScreen may warn you the first time. Click **More info**, then **Run anyway**. The full source code is in this repository if you want to check what it does!
 
## Requirements
 
- Windows PC with Sekiro: Shadows Die Twice on Steam
- The game has saved at least once (your save is found automatically at `%APPDATA%\Sekiro\<your Steam ID>\S0000.sl2`)
- The earlier version was tested on game version 1.06. This one still needs to be checked in game

It tracks:
- **This Run** (the bosses and idols for the playthrough you're on right now, starts over in New Game+)
- **Prayer Beads** (40 locations, grouped by region and source: boss drop, treasure, or shop purchase)
- **Gourd Seeds** (all 9 locations)
- **Prosthetic Tools** (all 10 base tools and their upgrades)
- **Bosses** (15 main bosses plus the 3 hidden boss achievements, with a warning on the ones you can miss)
- **Achievements** (all 34, checked off automatically from Steam's files on your PC)
- **Endings** (all 4 endings with a manual checklist to keep track of where youre at)
- **Key resources** (Lapis Lazuli and Treasure Carp Scales, counted across every character the tracker has seen)
- **Texts and Ninjutsu** (5 esoteric texts and 3 ninjutsu)

## How it works

Sekiro's PC save (`S0000.sl2`) is a proprietary binary container shared across FromSoftware's Souls engine:

1. **Parses the save container** splits it into its 10 individual character save slots
2. **Reads confirmed inventory offsets** (ported from community save-editor research) to check owned items, weapons, and goods quantities directly
3. **Reads a custom-discovered event flag table** found empirically by diffing before/after save snapshots around known item pickups to determine one-time pickup states that aren't reflected in inventory alone
4. **Cross-references flag IDs** captured live via [SoulSplitter](https://github.com/FrankvdStam/SoulSplitter)'s event flag logger while playing, mapping each one to a specific named location (the boss, idol, lapis, and carp scale flags come from SoulSplitter's lists and other community research)
5. **Serves the result** two ways: a headless watch loop that writes a JSON snapshot on every save change, or a local Flask dashboard with live-updating

No game files are modified. Everything is read-only

## Status

Gourd seeds are finished, all 9 have their flags now! Next up is testing and a need for input over what should be added or changed in the final product. The old dashboard was working with MY save file, but I still need to try this new one in game so that's where the testing comes in. It has a sidebar you can hide, a page for each category with the video guides right next to the items, and your current run as the home page. It starts in light mode, but dark mode is in the settings! The newer parts (bosses, idols, achievements, and the lapis and carp scale counts) need the most testing. The executable and download process are done too, and screenshots will be added here in the readme.

## Want to help?

I'd love that! You don't need to code. Try the tracker with your own save and tell me what doesn't match, correct a tip, or suggest a feature. If you do code, even better! The [contributing guide](CONTRIBUTING.md) has everything you need to get started.

# Google Sheet for all triggered event flags for each prayer bead/gourd seed drop in the game: 

Prayer Bead: 
https://docs.google.com/spreadsheets/d/17YkjiKnKZTHUHFSkf_SZK5KQrgrUO5_V1XxE4lfPpLA/edit?gid=0#gid=0

Gourd Seed:
https://docs.google.com/spreadsheets/d/1BUwN0m1CTA2TQ7v4epO_x-rUQetOO8YpWVOXCfMXSrE/edit?gid=0#gid=0

## Git Diagram on repo for more context:

[![Architecture diagram](https://gitdiagram.com/diagram-badge.svg)](https://gitdiagram.com/cadenbrannan2004-pixel/sekiro-tracker?utm_source=readme&utm_medium=badge)


## Credits

- Save file container structure adapted from [alfizari/Sekiro-Save-Editor](https://github.com/alfizari/Sekiro-Save-Editor)
- Event flag discovery informed by [SoulSplitter](https://github.com/FrankvdStam/SoulSplitter)'s wiki and live logger tooling
- Youtubers I used for the guides:
   - https://www.youtube.com/@Kenjidarou
   - https://www.youtube.com/@GuidesForUsAll
   - https://www.youtube.com/@Fextralife
   - https://www.youtube.com/@DarcbladeGuides
   - https://www.youtube.com/@GoldenOrder

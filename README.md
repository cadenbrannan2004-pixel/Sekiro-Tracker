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
- Most PCs don't need anything else installed. The app's window uses Microsoft's WebView2 Runtime, which comes with Windows 11 and is already on most Windows 10 PCs
- If the window stays blank or says it needs WebView2, install the **Evergreen Bootstrapper** from [Microsoft's WebView2 page](https://developer.microsoft.com/en-us/microsoft-edge/webview2/#download), then open the app again
- The game has saved at least once (your save is found automatically at `%APPDATA%\Sekiro\<your Steam ID>\S0000.sl2`)
- The earlier version was tested on game version 1.06. This one still needs to be checked in game

It tracks:
- **This Run** (the bosses and idols for the playthrough you're on right now, starts over in New Game+)
- **Prayer Beads** (40 locations, grouped by region and source: boss drop, treasure, or shop purchase)
- **Gourd Seeds** (all 9 locations)
- **Prosthetic Tools** (all 10 base tools and their upgrades)
- **Skills** (all 42 skills by tree, with the skill points you still need)
- **Farming** (routes for materials you can farm, plus where to find the rest! There are routes for sen and skill XP too, all split into early, mid, and late game, with a video for each route and pictures of what can drop. This one is just guides, it doesn't track how many you have)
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

Gourd seeds are finished, all 9 have their flags now! Next up is testing and a need for input over what should be added or changed in the final product. The old dashboard was working with MY save file, but I still need to try this new one in game so that's where the testing comes in. It has a sidebar you can hide, a page for each category with the video guides right next to the items, and your current run as the home page. It starts in light mode, but dark mode is in the settings! The newer parts (bosses, idols, achievements, and the lapis and carp scale counts) need the most testing. The executable and download process are done too, and here are a few screenshots with made-up progress!

![This Run, the home page](docs/screenshots/this-run.png)

![Prayer beads by area](docs/screenshots/prayer-beads.png)

![The endings checklists in dark mode](docs/screenshots/endings-dark.png)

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

Thank you to everyone here! This project wouldn't exist without your guides and research. None of these creators are involved with this project or endorse it, I just used their work and want you to find them.

**What the app links to**

- Youtubers I used for the guides ([every video is listed here](docs/handbook/credits.md)):
   - [Kenjidarou](https://www.youtube.com/@Kenjidarou): all the prayer beads, the Return and Purification endings, and the Demon Bell
   - [GuidesForUsAll](https://www.youtube.com/@GuidesForUsAll): all the gourd seeds
   - [Fextralife](https://www.youtube.com/@Fextralife): all the endings, plus pictures and tips from [their wiki](https://sekiroshadowsdietwice.wiki.fextralife.com/)
   - [Darcblade](https://www.youtube.com/@DarcbladeGuides): all the esoteric texts
   - [Golden Order](https://www.youtube.com/@GoldenOrder): all the prosthetic tools
   - [100% Guides](https://www.youtube.com/@100Guides): ending steps, Lapis Lazuli, the Great Colored Carp, and Bestowal Ninjutsu
   - [HarryNinetyFour](https://www.youtube.com/@HarryNinetyFour): all 42 Treasure Carp Scales
   - [Green3Eagle](https://www.youtube.com/@Green3Eagle): Ashina Castle idols
   - [Ziggy](https://www.youtube.com/@ziggy12): the way to the Demon of Hatred
   - [AmericanPsyFox](https://www.youtube.com/@AmericanPsyFox): the way to the Near Secret Passage idol
   - [SoLtronkV](https://www.youtube.com/@SoLtronkV): the Underbridge Valley idol
   - [Gachahub](https://www.youtube.com/@GachaHubs): the Riven Cave idol
- Youtubers I used for the farming routes:
   - [FightinCowboy](https://www.youtube.com/@FightinCowboy): rats, and the late game wax, Mercury, and Feeding Grounds farms
   - [Kauan Correa](https://www.youtube.com/@kauancorrea8000): the Hirata Estate bandits
   - [Kibbles Gaming](https://www.youtube.com/@VideoGameDataBank): the Hirata Estate spear monks
   - [Sensei Tweech](https://www.youtube.com/@SenseiTweech): the Ashina Castle farms
   - [NIROX](https://www.youtube.com/@TheRealNirox): the Senpou Temple monks
   - [ConnorHD3](https://www.youtube.com/@ConnorHD3): Fat Wax
   - [NoisiBoi305](https://www.youtube.com/@NoisiBoi305): Scrap and Adamantite at the Main Hall
   - [Moose Torrent](https://www.youtube.com/@MooseTorrent): Mibu Village
   - [Saltyman](https://www.youtube.com/@SaltymanGaming): the Hidden Forest ghosts
   - [FoamingStuff Ye](https://www.youtube.com/@foamingstuffye3951): gunpowder at the Gun Fort
   - [b3nje909](https://www.youtube.com/@userb3nje909): the Poison Pool
   - [Moses Daniel Abidnego](https://www.youtube.com/@mosesdanielabidnego7643): the second Hirata Estate visit
   - [CheezzTheMethod](https://www.youtube.com/@CheezzTheMethod): the late Ashina Castle farm
   - [JRPG Samurai](https://www.youtube.com/@JRPGSamurai): Mercury on the castle stairs
- Menu icon for the Farming page: ["route" from Lucide](https://lucide.dev/icons/route), under the [ISC license](THIRD_PARTY_NOTICES.txt)
- Item icons: they're the game's own, from the [Sekiro wiki on Wikidot](http://sekirothegame.wikidot.com/) and [the one on Fandom](https://sekiro-shadows-die-twice.fandom.com/) ([every file is listed here](docs/handbook/credits.md#item-icons)). They belong to FromSoftware and its publisher, and my MIT license doesn't cover them
- Pictures: [Gamepressure](https://www.gamepressure.com/sekiro-shadows-die-twice/), who I also used to check the tips

**Guides I used to write and check the tips**

- [PowerPyx](https://www.powerpyx.com/): collectibles, endings, bosses, and trophies
- [Sekiro Wiki on Fandom](https://sekiro.fandom.com/) and everyone who edits it: items, bosses, and endings
- [GameWith](https://gamewith.net/sekiro/): locations and endings
- [Samurai Gamers](https://samurai-gamers.com/): walkthroughs and item lists
- [Hold To Reset](https://holdtoreset.com/): endings, idols, and Lapis Lazuli
- [Game Save Lab](https://gamesavelab.com/): achievements and endings you can miss
- [EzzyGameStats](https://ezzygamestats.com/): skills, and what to do before the Divine Dragon
- Chief Queef's [Man Without Equal guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2771103177) on Steam, and the players in the Steam discussions: which bosses count
- S3lphia's [Useful Farms Throughout Sekiro](https://steamcommunity.com/sharedfiles/filedetails/?id=3303599255) on Steam: farming routes
- [Seven Swords](https://sevenswords.uk/): farming spots
- [Kenjidarou's crafting materials video](https://youtu.be/8XeUzViOJAg) and [Sloppy Moses Gaming's upgrade materials video](https://youtu.be/EFo2vLjaNGk): where every upgrade material comes from

**Save file and event flag research**

- Save file container structure adapted from [alfizari/Sekiro-Save-Editor](https://github.com/alfizari/Sekiro-Save-Editor), and so is the inventory reader
- Event flag discovery informed by [SoulSplitter](https://github.com/FrankvdStam/SoulSplitter)'s wiki and live logger tooling, plus its boss and idol lists
- [thefifthmatt/SoulsRandomizers](https://github.com/thefifthmatt/SoulsRandomizers): notes on what each item and event flag means
- [yenix4/ArchipelagoSekiro](https://github.com/yenix4/ArchipelagoSekiro): a second list to check the carp scales and Lapis Lazuli against
- [soulsmods/Paramdex](https://github.com/soulsmods/Paramdex): item and skill IDs
- [Bonfire](https://github.com/aparke15/bonfire) by aparke15, [ER Save Manager](https://github.com/Hapfel1/er-save-manager) by Hapfel1, [Omnexa](https://github.com/harshit51290/Omnexa) by harshit51290, and [SoulsSaveManager](https://github.com/soarqin/SoulsSaveManager) by soarqin: how each character is stored in the save

The diagram above is made with [GitDiagram](https://gitdiagram.com/). Sekiro: Shadows Die Twice belongs to FromSoftware and its publishers, and this is an unofficial fan project.

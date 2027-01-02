# Video and picture links

The links added for v2.0.0 are all in [links.js](../../web/links.js), one line each. Beads, seeds, tools, texts, and the four ending guides had videos already, and those stay beside each item in the Python maps.

## Change a link

- **Swap:** replace the address on its line. `t=` in a video address is the start time in seconds.
- **Remove:** delete `video` or `pictures` from the line, or the whole line. The button goes with it.
- **IDs, never names:** `idol:` is the idol's flag, `boss:`, `step:` and `ending:` are the IDs in the Python maps, `item:` is the game's item ID, `page:` is the section, `farm:` is the route's ID in [farming_map.py](../../sekiro_tracker/farming_map.py), and `choice:owl` is the story choice. A renamed item keeps its links. `item` in each line is only a label for people editing the file.
- **Pictures:** Fextralife and Gamepressure pages only. The player's browser opens them. Never copy or embed the pictures on those pages. The game's own item icons on the Farming page are [the one exception](decisions.md#accepted-direction--2026-12-31).
- **Tests:** [test_links.py](../../tests/test_links.py) checks every ID, address, and start time. [test_window.py](../../tools/test_window.py) checks in a real app window that spoiler links stay hidden until opened, that no row has two play buttons, and that a pictures link goes to the browser.

## Checked by the owner

On 2026-12-30 the owner confirmed the videos for Underbridge Valley, Riven Cave, Flames of Hatred, Near Secret Passage, and the Demon of Hatred. That covers the videos only. Nothing was tested in the game.

A link that still needs a look can have a `check` note on its line. None do now.

## If a video doesn't start

Checked on 2026-12-30. Nothing in the app needed fixing.

- **The click starts it.** The browser allows sound because the player just clicked, and the player's `allow="autoplay"` passes that on to YouTube. Keep that attribute. Without it the video waits, and one click on it starts it. The Farming page leaves it out on purpose, since its video is already showing and should wait for a click.
- **Late start times are fine.** Videos starting from 1:12 to 14:06 played with sound in a macOS app window. They also played in normal Chrome, one after another in one player.
- **Automated Chrome is different.** YouTube asks it to pass a browser check and sends no video past about the first minute. A click doesn't help. Don't use it to judge whether a video plays.
- **A covered window can wait.** In normal Chrome, videos didn't start while the test window was in the background.
- **Not checked:** the Windows app window. Play a few videos there with late start times.

## How each link was confirmed

Checked on 2026-12-30. Video starts come from chapters, descriptions, and transcripts. Nobody checked them in the game, and only [the five above](#checked-by-the-owner) were checked by the owner. Every wiki page was opened, and its pictures were looked at, up to eight on the longer pages.

| Item | Video | How the start was confirmed | Pictures |
| --- | --- | --- | --- |
| Old Grave | Kenjidarou, Purification ending, 1:30 | Chapter "How to find the Old Grave Idol" | Shows the idol |
| Great Serpent Shrine | Green3Eagle, Ashina Castle idols, 14:06 | Chapter and description "Great Serpent Shrine" | Shows the shrine |
| Ashina Reservoir | Green3Eagle, Ashina Castle idols, 0:44 | Chapter and description "Ashina Reservoir" | Shows the idol through the gate |
| Underbridge Valley | SoLtronkV, Underbridge Valley idol, 0:00 | Whole 55-second video is this idol (title) | Shows the path to it |
| Bell Demon's Temple | Kenjidarou, Demon Bell, 1:21 | Transcript: "go from the Shugendo Idol upwards to the right" | Shows the room; the text names the idol |
| Sunken Valley Cavern | Kenjidarou, Dragon's Return ending, 3:33 | Chapter on the kite route; transcript follows it to the cave | Shows the kite; the text ends at this idol |
| Riven Cave | Gachahub, Riven Cave idol, 0:00 | Whole 89-second video is this idol (title and description) | Shows the bridge before it; the text ends at this idol |
| Bodhisattva Valley | None |  | Shows the idol |
| Feeding Grounds | 100% Guides, Great Colored Carp, 1:01 | Transcript: "from the palace grounds", reaching the idol at 1:39 | Shows the idol |
| Near Pot Noble | 100% Guides, Lapis Lazuli, 2:20 | Transcript: route from the Palace Grounds idol to the Pot Noble | Shows the rooftops and the ledge to it |
| Flames of Hatred | Ziggy, Flames of Hatred idol, 0:00 | Whole 137-second video is this route (title) | Shows the route with an arrow, and the idol boxed |
| Near Secret Passage | AmericanPsyFox, path after the Divine Dragon, 4:54 | Transcript: "we want to head over to the reservoir", idol found at 6:22 | None |
| Story choice: Owl on the castle roof | Fextralife, All endings, 6:49 | Chapter "Aid or Betray Kuro" | Shows the choice and what follows if you refuse |
| Return: refuse Owl | Fextralife, All endings, 6:49 | Chapter "Aid or Betray Kuro" | None |
| Return: take Rice three times | Kenjidarou, Dragon's Return ending, 1:28 | Chapter "Divine Child of Rejuvenation" | None |
| Return: the Persimmon | Kenjidarou, Dragon's Return ending, 1:59 | Chapter "Finding a persimmon" | None |
| Return: give Kuro the rice | Kenjidarou, Dragon's Return ending, 2:20 | Chapter "Rice to Kuro" | None |
| Return: Holy Chapter: Infested | Kenjidarou, Dragon's Return ending, 0:20 | Chapter "Acquiring Holy Chapter: Infested"; transcript covers the monk, then the pond | None |
| Return: find her in the Halls of Illusion | Kenjidarou, Dragon's Return ending, 2:51 | Transcript: "she has moved ... go to the hall of Illusions" | None |
| Return: Holy Chapter: Dragon's Return | Kenjidarou, Dragon's Return ending, 3:06 | Chapter "Acquiring Holy Chapter: Dragon's Return" | None |
| Return: both Serpent Viscera | Kenjidarou, Dragon's Return ending, 3:33 | Chapters "Finding and killing the Great Serpent", then the second one at 4:46 | None |
| Return: Kuro's incense scene | 100% Guides, All endings, 2:21 | Transcript: "go downstairs and talk to Kuro ... until he lights the incense" | None |
| Return: Frozen Tears | Kenjidarou, Dragon's Return ending, 6:06 | Chapter "Acquiring the Frozen Tears" | None |
| Return: the last choice | Kenjidarou, Dragon's Return ending, 6:40 | Chapter "Receiving the ending" | None |
| Purification: refuse Owl | Fextralife, All endings, 6:49 | Chapter "Aid or Betray Kuro" | None |
| Purification: listen in on Kuro | 100% Guides, All endings, 2:21 | Transcript: the incense, then "going behind this wall" at 3:05 | None |
| Purification: Emma upstairs | Kenjidarou, Purification ending, 0:45 | Chapter "Emma at the castle" | None |
| Purification: Emma at the Old Grave | Kenjidarou, Purification ending, 1:30 | Chapters "How to find the Old Grave Idol", then "Emma at the Old Grave" at 1:47 | None |
| Purification: behind the Dilapidated Temple | Kenjidarou, Purification ending, 1:54 | Chapter "Emma at the Dilapitated Temple" (their spelling) | None |
| Purification: the bell from Emma | 100% Guides, All endings, 4:25 | Transcript: "confront Emma", then ask about what you heard | None |
| Purification: use the bell to reach Owl (Father) | 100% Guides, All endings, 4:49 | Transcript: with the bell charm, "go to Hirata again" by the idol. Covers getting there, not how to win | None |
| Purification: the last choice | Kenjidarou, Purification ending, 2:26 | Chapter "Receiving the ending" | None |
| Immortal Severance: stay loyal to Kuro | Fextralife, All endings, 6:49 | Chapter "Aid or Betray Kuro" | None |
| Immortal Severance: the last choice | Fextralife, All endings, 15:56 | Chapter "Dragon Tears Used for Immortal Severance Ending" | None |
| Shura: side with Owl | 100% Guides, All endings, 0:23 | Creator's timestamp "Shura 00:23" | None |
| Great Serpent | Kenjidarou, Dragon's Return ending, 3:33 | Chapter "Finding and killing the Great Serpent" | 14 pictures of the kite route |
| Great Colored Carp | 100% Guides, Great Colored Carp, 0:23 | Transcript: "the first thing we have to do", through to the whisker at 4:06 | Shows the place and the carp |
| Headless Ape | 100% Guides, Bestowal Ninjutsu, 0:30 | Transcript: "come to the Hidden Forest ... idol and back track into the cave" | Shows the cave |
| Guardian Ape (Mortal Blade) | 100% Guides, Bestowal Ninjutsu, 0:30 | Transcript: same route, then the Mortal Blade at 1:14 | None |
| Owl (Father) | 100% Guides, All endings, 2:21 | Transcript: every step to unlock him, in order | 21 pictures, almost one per step |
| Demon of Hatred | Ziggy, Flames of Hatred idol, 0:00 | Title: "How to get to the Demon of Hatred" | Shows the route with an arrow |
| Bestowal Ninjutsu | 100% Guides, Bestowal Ninjutsu, 0:30 | Title and transcript | None |
| Lapis Lazuli | 100% Guides, Lapis Lazuli, 0:27 | Transcript: "the first one is going to be here", covers all six | None |
| Treasure Carp Scale | HarryNinetyFour, All 42 scales, 0:01 | Chapters for every area, all 42 | None |
| Prayer beads | None |  | 46 pictures. None for the Fountainhead lake chest (from the tips review) |
| Gourd seeds | None |  | 15 pictures. None for Fountainhead Palace (from the tips review) |
| Return ending | None |  | 22 pictures, almost one per step |
| Purification ending | None |  | 21 pictures, almost one per step |

The farming links are checked in [Farming routes and sources](farming.md#videos).

## No link, and why

- **Hirata Estate - Hidden Temple and Bottomless Hole idols:** no video start or picture could be confirmed.
- **The other 41 idols:** they are on the main path, or the player passes them on the way.
- **Other bosses, and Bloodsmoke and Puppeteer Ninjutsu:** the story leads to them.
- **Ending steps that only say a boss was beaten, the key items, and the two rice ball steps:** the ending's own guide covers them.

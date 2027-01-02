# Farming routes and sources

The routes are in [farming_map.py](../../sekiro_tracker/farming_map.py), and their videos are in [links.js](../../web/links.js). Researched on 2026-12-31 from guides, wikis, and videos. **Nobody has tested them in the game for this project.**

**To change a route,** edit it in `farming_map.py`. A `*` after a drop marks what the route is farmed for. Never rename an ID, because the video link uses it. Keep `summary` to one or two short sentences that say where the route goes and who you fight. The page already shows the starting idol, and the video shows the rest. [test_farming.py](../../tests/test_farming.py) checks that every material has a route or a reason at every stage, that idols are real, and that every item has its icon.

## What the 30 upgrades need

| Material | Total | Material | Total |
| --- | --- | --- | --- |
| Scrap Iron | 91 | Lump of Fat Wax | 40 |
| Scrap Magnetite | 63 | Lump of Grave Wax | 17 |
| Adamantite Scrap | 32 | Lapis Lazuli | 10 |
| Black Gunpowder | 30 | Phantom Kunai | 1 |
| Yellow Gunpowder | 29 | Pine Resin Ember | 1 |
| Fulminated Mercury | 19 | Malcontent's Ring | 1 |

Plus 35,700 sen. The totals add up each upgrade on Fextralife's tool pages. Height of Technique needs 125 skill points, about 2.9 million XP on Fextralife's table.

**Where sources differ**

- **Scrap Iron:** 91 from Fextralife's tool pages, PowerPyx, and Fandom. Fextralife's summary says 88, and GameVoyagers says 86.
- **Scrap Magnetite:** PowerPyx says Phoenix's Lilac Umbrella costs 6. The others say 4.
- **Adamantite Scrap:** Fandom says Sen Throw costs 4, and the others say 2. PowerPyx leaves out 4 for Lazulite Sabimaru. GameVoyagers totals 28.
- **GameVoyagers** also differs on Lazulite Shuriken, Spring-load Flame Vent, and Leaping Flame. No other source agrees with it.

## Routes

| Stage | Route | Idol | Confidence | Main sources | Notes |
| --- | --- | --- | --- | --- | --- |
| Early game | Rats past the Castle Gate (`castle-gate-early`) | Ashina Castle Gate | High | Fextralife, FightinCowboy, Sensei Tweech | Two videos give 280 to 300 XP. |
| Early game | Hirata Estate bandits (`hirata-bandits-early`) | Hirata Audience Chamber | High | Fextralife, Gamepressure, the Steam guide | Fextralife gives 190 XP and 200 sen a minute for the short loop. Gamepressure gives 35 XP for each bandit. |
| Early game | Hirata Estate spear monks (`hirata-spears-early`) | Hirata Estate - Main Hall | Medium | Kibbles Gaming, Fextralife (drops) | One player says the iron dried up. Nobody explains why. The way there, down the well and through the cave, is from PowerPyx and the video's frames. |
| Early game | Ashina Castle samurai (`antechamber-early`) | Upper Tower - Antechamber | High for XP, medium for Magnetite | Fextralife, GameWith, Sensei Tweech, the Steam guide | Only Fextralife lists Adamantite here. |
| Early game | Senpou Temple monks (`senpou-early`) | Senpou Temple, Mt. Kongo | High | JorRaptor, Fextralife, Gamepressure | JorRaptor counted 1,131 XP and 455 sen before Genichiro. The Large Fan is a pickup by the statue, not a drop, from [GameWith](https://gamewith.net/sekiro/article/show/8562) and [Shacknews](https://www.shacknews.com/article/110772/prosthetic-tool-locations-sekiro-shadows-die-twice). |
| Mid game | Senpou Temple monks for wax (`senpou-mid`) | Senpou Temple, Mt. Kongo | High | Gamer Guru, Fextralife, Kenjidarou | Older videos claim over 3,000 sen. A newer one got about 1,000 with Golden Vortex and 1,500 with a balloon. |
| Mid game | Guards outside the Main Hall (`main-hall-mid`) | Main Hall | High for iron and Magnetite, medium for Adamantite | NoisiBoi305, Kenjidarou, Fextralife | Reports run from Magnetite almost every time to one for every 50 iron, with no Adamantite. One player got both only after the first item drop skill. |
| Mid game | Mibu Village ninja and villagers (`mibu-village-mid`) | Mibu Village | High | Moose Torrent, Fextralife, Seven Swords, the Steam guide | 784 XP is in two sources. |
| Mid game | Hidden Forest ghosts (`hidden-forest-mid`) | Hidden Forest | High | Gamepressure, GameWith, Saltyman, Fextralife (XP) | Fextralife and Saltyman's description both name Yashariku's Sugar, and Saltyman calls it rare. See [the ghosts](#not-settled). |
| Mid game | Ashina Castle after the first attack (`antechamber-mid`) | Upper Tower - Antechamber | High | Fextralife, Sensei Tweech, the Steam guide | Only Kenjidarou lists Yellow Gunpowder here. |
| Mid game | Gun Fort gunners (`gun-fort-mid`) | Gun Fort | High | Murad Zero, Kenjidarou, Fextralife | If Yellow Gunpowder doesn't drop, Kenjidarou says to play further. |
| Mid game | Poison Pool cannoneers (`poison-pool-mid`) | Poison Pool | Medium | Fextralife, Murad Zero, Sloppy Moses Gaming, b3nje909 | One player got 3 Mercury in 3 to 4 minutes. A Steam comment says none drops before the Divine Dragon. See [Mercury](#not-settled). |
| Late game | Okami Warrior by the lake (`feeding-grounds-late`) | Feeding Grounds | High for XP, medium for Adamantite | Fextralife, FightinCowboy | 1,060 XP and 130 sen for each kill. |
| Late game | Nobles by the Flower Viewing Stage (`flower-viewing-late`) | Flower Viewing Stage | High | FightinCowboy, the Steam guide, Fextralife | The drop rate is one author's guess. |
| Late game | Hirata Estate, second visit (`hirata-second-late`) | Hirata Audience Chamber | High for XP, medium for drops | Fextralife, Moses Daniel Abidnego | Fextralife gives 3,770 XP and 560 sen a minute. The video's creator says to ring the Demon Bell. |
| Late game | Red guards on the outskirts stairs (`stairway-late`) | Outskirts Wall - Stairway | High | Fextralife, FightinCowboy, Sloppy Moses Gaming, GameWith, Seven Swords | Fextralife counted 3,972 XP and 692 sen in a first playthrough. GameWith's 8,400 has no conditions, so it isn't used. |
| Late game | Ashina Castle after the second attack (`antechamber-late`) | Upper Tower - Antechamber | High | The Steam guide, CheezzTheMethod, Fextralife | The video is New Game+, so it shows about twice the XP. |
| Late game | Golden Vortex on the castle stairs (`castle-stairs-late`) | Ashina Castle | High | JRPG Samurai, the Steam guide, Fextralife | [DBLTAP](https://www.dbltap.com/posts/6329389-fulminated-mercury-sekiro-how-to-farm-and-where-to-use-it) also says to run up the stairs from the idol. The video calls the start "Ashina Castle's Gate", but its frames show the Ashina Castle idol. |

Drops come from Fextralife's item and enemy pages, Fandom, Kenjidarou, and what the videos show.

**Order.** The page shows an item's routes in the order of `farming_map.py`: early, mid, late, with the best first inside a stage. Best means the most XP or sen a minute, or the most trusted source for a material. These are our judgment, not a test:

- **Early XP and sen:** the Castle Gate rats and Senpou Temple are close at about 560 XP a minute. The rats come first because they need no tool upgrade. Senpou gives slightly more sen a minute than the Hirata bandits.
- **Mid XP:** the Hidden Forest ghosts give the most a minute, then the Mibu Village ninja.
- **Mid Magnetite and Adamantite:** the castle comes before the Main Hall, because players disagree so much on the Main Hall's drops.
- **Late Mercury and Yellow Gunpowder:** Golden Vortex on the castle stairs hits a whole group at once, so it comes before the outskirts stairs. No source compares their rates.
- **Late XP, Magnetite, and Adamantite:** the outskirts stairs give the most XP. For materials, the castle comes first because its sources are stronger and each run is short.

## Gaps

Each stage without a route has one short reason in `gaps`. Stages that share a reason use the same words, so the page can combine them.

| Stage | Material | Why |
| --- | --- | --- |
| Early | Adamantite Scrap | Fextralife lists it from castle samurai, but nobody farms it there. |
| Early | Yellow Gunpowder | Rare from gunners until later. |
| Early | Fulminated Mercury | No source has it this early. |
| Early | Lump of Fat Wax | Gamer Guru ran the monks 4 or 5 times before Genichiro and got none. With every boost it can drop. |
| Early, mid | Lump of Grave Wax | Senpou monks and the bell ringer near the Water Mill drop it very rarely. |
| Late | Black Gunpowder | Merchants sell it for 150 sen, and the Gun Fort still works. |

**Lapis Lazuli can't be farmed.** The page links to its places on Materials & Texts. FightinCowboy and Sloppy Moses Gaming each tried for about two hours and got none.

## Routes that close

- **Siding with Owl:** none of the six late routes open, because that run never reaches Fountainhead Palace, the second Hirata Estate visit, or the second castle attack. The late stage has a warning, and its visible line doesn't name the choice. All seven mid routes come before the choice. For afterwards, the only source is [a Steam thread](https://steamcommunity.com/app/814380/discussions/0/1644290549103611441/): one player recommends the Hidden Forest ghosts, and another says the Outskirts stairway isn't there. The other six mid routes are unconfirmed after the choice.
- **Second Hirata Estate visit:** [Fextralife](https://sekiroshadowsdietwice.wiki.fextralife.com/Hirata_Estate), [a Steam guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2908590429), and [SuperSoluce](https://video-game-guide-walkthrough.supersoluce.com/solution/sekiro-shadows-die-twice-guide-walkthrough/sekiro-main-areas/hirata-estate-2nd-memory/) list different enemies from the bridge onward, and both later idols must be found again. That replaces the bandits by the Audience Chamber. None of them says if the two spear monks in the bamboo stay.
- **Father's Bell Charm:** it must come before the Divine Dragon. Guides disagree on Owl (Father) after the dragon, so the route says to go before it if possible.
- **Castle attacks:** the first ends the early Antechamber route, and the second ends the mid one.

## Not settled

- **Hidden Forest ghosts:** Fextralife's [Time of Day](https://sekiroshadowsdietwice.wiki.fextralife.com/Time_of_Day) page says they come at evening, after three of Genichiro, the Folding Screen Monkeys, the Guardian Ape, and the Corrupted Monk, and only if Genichiro was first. Gamepressure only says the stronger ones need story progress. A Steam player says the Mortal Blade is enough. The [Reddit thread](https://www.reddit.com/r/Sekiro/comments/naoiy7) with more reports couldn't be opened from here.
- **Mercury at the Poison Pool:** Fextralife says it starts at evening, at very low rates, and only with the Demon Bell. Kenjidarou calls it very rare there. A Steam comment says none drops before the Divine Dragon.
- **Adamantite at the Main Hall:** NoisiBoi305 and Fextralife both say after the Guardian Ape, but Fextralife's wording is "seems to be". It isn't confirmed as a requirement.
- **First castle attack:** guides disagree on whether it needs the Mortal Blade. [More on that](tips.md).
- **Single sources:** Adamantite from early castle samurai comes only from Fextralife. Yellow Gunpowder from the castle ninjas comes only from Kenjidarou. The route notes say so.

## One-off materials

The Farming page links to these on Materials & Texts. Their texts are the `note` of each one in `farming_map.py`.

| Material | Where | Can it be missed? | Sources |
| --- | --- | --- | --- |
| Phantom Kunai | Anayama near Outskirts Wall - Stairway, 3,000 sen | No. The Offering Box sells it later for 4,500. | Fandom, Kenjidarou, Murad Zero |
| Pine Resin Ember | Roof of the last house down the side road in Mibu Village | No source says so | Fandom, Fextralife, Kenjidarou, Sloppy Moses Gaming |
| Malcontent's Ring | The Shichimen Warrior in the Guardian Ape's Burrow, after the Headless Ape is severed | No source says so | Fandom, Kenjidarou, Sloppy Moses Gaming |

## What changes drops

- **Story progress:** drops improve after Genichiro and again after the Guardian Ape, from Kenjidarou, Gamer Guru, and Fextralife. Fextralife says Mercury needs the Demon Bell until Fountainhead Palace opens.
- **Boosts:** the Demon Bell, Virtuous Deed, balloons, and Golden Vortex are on the page. The bell doesn't raise XP.
- **Patches:** Fextralife's patch notes list no cut to XP or farming. One patch raised Divine Confetti from castle samurai.
- **Not confirmed:** whether the rats past the Castle Gate stay after the later attacks.

## Videos

All were public on 2026-12-31. Every start was confirmed, but nobody watched every video in full.

The page puts the video first and keeps the text to a short summary, so each video should show the run from the idol to the next rest. Timestamped frames were checked for that on 2026-12-31. These are the weaker ones:

- **Ashina Castle samurai** and **Ashina Castle after the first attack:** the idol and the kills are clear, but not the way back.
- **Hirata Estate spear monks:** the picture shows the whole run, but the creator mostly talks about the iron drying up. The other four videos of these monks that were checked don't start from the idol.
- **Senpou Temple monks:** the video stops for item menus near the end.

| Route | Video | How the start was confirmed |
| --- | --- | --- |
| Rats past the Castle Gate | [FightinCowboy, 0:23](https://youtu.be/Dc7KzmEVv9g?t=23) | Transcript: "starting off from the Ashina Castle Gate idol" |
| Hirata Estate bandits | [Kauan Correa, 1:38](https://youtu.be/n-huNxCiUdI?t=98) | Description names both idols. Frames show the rest at one, both groups, and the other idol. No captions |
| Hirata Estate spear monks | [Kibbles Gaming, 0:12](https://youtu.be/GiAYmMxzEVY?t=12) | Frames show the idol, the well, the cave, both monks, and the idol again at 1:58 |
| Ashina Castle samurai | [Sensei Tweech, 5:35](https://youtu.be/Zy96eSrOpl8?t=335) | Chapter and transcript |
| Senpou Temple monks | [NIROX, 0:16](https://youtu.be/OeW_pV8X_ug?t=16) | Frames show the travel menu, the idol, the groups, and a Homeward Idol at the end. No captions |
| Senpou Temple monks for wax | [ConnorHD3, 0:54](https://youtu.be/DTkACswTqVA?t=54) | Frames show the idol's name, the monks, and a Homeward Idol at the end. No captions |
| Guards outside the Main Hall | [NoisiBoi305, 1:09](https://youtu.be/vyenS-aX-5o?t=69) | Chapter "The farming route" |
| Mibu Village ninja and villagers | [Moose Torrent, 0:26](https://youtu.be/2ZnepmgzvBc?t=26) | Transcript: "from that first Sculptor's Idol" |
| Hidden Forest ghosts | [Saltyman, 0:05](https://youtu.be/JLLLxc25YYY?t=5) | Frames show the idol, then the route. No captions |
| Ashina Castle after the first attack | [Sensei Tweech, 6:57](https://youtu.be/Zy96eSrOpl8?t=417) | Chapter and transcript |
| Gun Fort gunners | [FoamingStuff Ye, 0:00](https://youtu.be/S0NG_qHnxho?t=0) | Description names the idol and the crier. Frames show the idol, the kills, and the rest. No captions |
| Poison Pool cannoneers | [b3nje909, 0:02](https://youtu.be/sv16n0lS06I?t=2) | Frames show the Poison Pool idol, all three cannoneers, and the rest. No captions |
| Okami Warrior by the lake | [FightinCowboy, 5:04](https://youtu.be/TFY2LAk4Bzs?t=304) | Transcript: "over to the feeding grounds" |
| Nobles by the Flower Viewing Stage | [FightinCowboy, 3:25](https://youtu.be/TFY2LAk4Bzs?t=205) | Frames show two full runs from the idol and back. The chapter starts earlier, in menus |
| Hirata Estate, second visit | [Moses Daniel Abidnego, 0:00](https://youtu.be/wo57xJKZrNI?t=0) | Description names the idol and the enemy. Frames agree. No captions |
| Red guards on the outskirts stairs | [FightinCowboy, 5:35](https://youtu.be/TFY2LAk4Bzs?t=335) | Chapter and transcript |
| Ashina Castle after the second attack | [CheezzTheMethod, 0:13](https://youtu.be/GL7TxmOsRTg?t=13) | Transcript: "The spot is in Ashina Castle, the Antechamber" |
| Golden Vortex on the castle stairs | [JRPG Samurai, 1:26](https://youtu.be/By5LqEXG8E0?t=86) | Frames show the rest, the stairs, the red guards, and the way back to the idol |

Two routes also open Gamepressure's farming page. Its pictures show the Hirata Estate courtyard and both Hidden Forest ghosts.

## Sources

- **Wikis:** Fextralife's [skill XP](https://sekiroshadowsdietwice.wiki.fextralife.com/Skill_Points_and_Experience), item, enemy, and tool pages. The [Fandom wiki](https://sekiro.fandom.com/).
- **Guides:** [Gamepressure](https://www.gamepressure.com/sekiro-shadows-die-twice/xp-and-gold-farming/zcc07b), [GameWith](https://gamewith.net/sekiro/article/show/8511), [S3lphia's Steam guide](https://steamcommunity.com/sharedfiles/filedetails/?id=3303599255), [Seven Swords](https://sevenswords.uk/), [PowerPyx](https://www.powerpyx.com/), and GameVoyagers (costs only).
- **Videos used only as sources:** [Guides Gamepressure, Hirata Estate](https://youtu.be/FQgJnD1R6RE), [JorRaptor, Senpou monks](https://youtu.be/dkxVSikN-gs), [Gamer Guru, Fat Wax](https://youtu.be/cNxQ4GIkOig), [Murad Zero, upgrade materials](https://youtu.be/iEGNiDVbIqw), [Kenjidarou, crafting materials](https://youtu.be/8XeUzViOJAg) and [Sloppy Moses Gaming, upgrade materials](https://youtu.be/EFo2vLjaNGk).

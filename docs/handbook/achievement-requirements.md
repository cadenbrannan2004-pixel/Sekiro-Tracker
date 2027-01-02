# Achievement requirements

What each of the 34 achievements really needs, what can lock it out, and how the tracker could follow it. This is M3 research, read on 2026-12-29. [PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23) corrected the mistakes it found in the app.

**Nothing here has been checked in the game.** The sources are guides, wikis, player reports, and published item lists. The main bosses' [save flags](research.md#boss-flags) are the exception. They were checked against public saves.

## Short version

**Four choices and deadlines matter most:**

1. **Owl's question on the castle roof.** Siding with Owl ends the run at the Shura ending. It closes Fountainhead Palace, the other three endings, every Lapis Lazuli, and seven boss achievements for that run.
2. **Killing the Divine Dragon.** Before this, get the Father's Bell Charm for Purification and finish the Divine Child's quest for Return. Sources agree on the bell. For Return this is only the safe advice, because some players finished it later.
3. **Emma's question about Kuro.** Agree that he must not die. Otherwise the Purification quest does not continue.
4. **Starting New Game+.** Any Lapis Lazuli left behind is gone for that run. The full set needs ten, with at most six per run, so finishing in two loyal runs takes at least four from each.

**More than one run is needed for** Man Without Equal, Master of the Prosthetic, the four endings together, and so Sekiro itself. The whole set takes four runs, or two if the player restores save backups ([PowerPyx][px-guide], [Fextralife][fx-endings]). Anything else missed can be picked up in a later run.

**The tracker could cover these next:** prosthetic upgrades with the Lapis Lazuli still needed, then skills. Main boss kills for the selected character are now shown. The other item IDs are published but still need checking against a real save.

**We also found mistakes in the app, now corrected.** The scale target of 42 was not an achievement requirement, one boss was listed in the wrong area, and the ending checklists left out key steps. See [Discrepancies](#discrepancies-in-the-app).

## How to read this page

| Label | Meaning |
| --- | --- |
| High | At least two separate sources agree and none disagree. |
| Medium | One detailed source, or sources that agree on the main point but not the details. |
| Low | A conflict, a single claim, or player reports only. |

**Fandom may not open.** Its pages can show an access challenge, and a reviewer could not open any of them. We read them through the wiki's public API. Every High rating here has two sources without Fandom. Fandom links are extra support, or are marked as the only source.

Wikis copy from each other and from guides, so agreement is weaker than it looks. **Run** means one journey, either the first game or a New Game+ cycle. **Loyal run** means refusing Owl. **Candidate** means a published ID or method that nobody has confirmed on our own saves.

Steam can report whether any of the 34 is unlocked on the account. It cannot say which pieces the selected character has. "Steam only" below means we have no candidate for reading it from the save.

## Deadlines

| Moment | What it closes for this run | What still works | Confidence |
| --- | --- | --- | --- |
| Siding with Owl on the roof | Fountainhead Palace, the three other endings, all Lapis Lazuli, the last gourd seed, and Great Shinobi Owl, Owl (Father), True Corrupted Monk, Divine Dragon, Demon of Hatred, Sword Saint Isshin, and the Great Colored Carp ([PowerPyx][px-guide], [Fextralife][fx-ng], [GameSaveLab][gsl], [Fandom][fd-seed]) | Everything can be done in a later loyal run. | High |
| Refusing Owl | Emma and Isshin Ashina, the Shura bosses ([PowerPyx][px-endings], [GameSaveLab][gsl], [Gamepressure][gp], [Fandom][fd-shura]) | A later run that sides with Owl. | High |
| Collecting the Mortal Blade, Lotus of the Palace, and Shelter Stone | Some Ashina Castle minibosses leave ([PowerPyx][px-beads], [Fextralife][fx-beads], [Fandom][fd-box]) | Their beads move to the Offering Box at the Dilapidated Temple for sen, or return in New Game+. | High |
| Killing the Divine Dragon without the Father's Bell Charm | Purification, Owl (Father), and two prayer beads ([PowerPyx][px-endings], [its bead guide][px-beads], [EzzyGameStats][ez-dragon], [GameSaveLab][gsl], [Fandom][fd-bell]) | Immortal Severance, and Return if its quest is done. | High |
| Killing the Divine Dragon before the Divine Child's quest is done | Possibly Return. The guides say to finish first, but players report finishing later. See [Return](#return). | Immortal Severance, and Purification if its quest is done. | Low, sources conflict |
| Killing the Divine Dragon without the Young Lord's Bell Charm | The first Hirata Estate visit, with its three beads and unique items ([Fandom][fd-young-bell]) | A later run. This would also cost Lady Butterfly and three prosthetic tools. | Low, one source |
| Starting New Game+ | Lapis Lazuli not yet collected ([PowerPyx][px-guide], [Fextralife][fx-ng], [Fandom][fd-ng]) | Up to six more in the next loyal run. | High |

**Conflict — Owl (Father) after the Divine Dragon.** PowerPyx tested this and could still fight him while holding the bell. Fandom's bell page agrees. Fandom's ending page and some players say the whole quest must be finished first. The safe advice is to fight him first.

## All 34 achievements

"Carries over" describes whether progress survives New Game+. Fextralife and Fandom agree that tools, upgrades, gourd uses, stats, and most items and skills do ([Fextralife][fx-ng], [Fandom][fd-ng]), and [PowerPyx][px-guide] says the same of collectibles, skills, and upgrades.

### Collection and upgrades

| Achievement | What it needs | Can it be missed? | Runs | Carries over | Tracked today | Possible detection | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sekiro | The other 33 achievements. | Only through them. | 4, or 2 with backups | Yes, on Steam | Steam | Steam only | High |
| Master of the Prosthetic | All 30 upgrades across 10 tools. See [Prosthetic upgrades](#prosthetic-upgrades). | Not permanently. Shura runs give no Lapis Lazuli. | At least 2 loyal | Yes | Upgrade counts per tool | Inventory item, already read | High |
| Lazuline Upgrade | Any one of the four Lazulite upgrades. | Needs a loyal run. | 1 loyal | Yes | Upgrade counts, not named | Inventory item, candidate | High |
| All Prosthetic Tools | 10 tools, fitted by the Sculptor. | See [Collectibles](#collectibles). | 1 | Yes | Owned tools | Inventory item, already read | High |
| Height of Technique | All 42 skills in the five trees, 125 skill points. See [Skills](#skills). | Needs the Mushin text, so not in an early Shura run. | 1 loyal, with grinding | Mostly | Esoteric texts only | Inventory item, candidate | Medium |
| Master of the Arts | The final skill of any one tree. | No. | 1 | Yes | Nothing | Inventory item, candidate | Medium |
| All Ninjutsu Techniques | Bloodsmoke from Genichiro, Puppeteer from the Folding Screen Monkeys, and Bestowal from the Headless Ape in Ashina Depths, finished with the Mortal Blade ([PowerPyx][px-ninjutsu], [Fextralife][fx-bestowal], [Gamepressure][gp]). | Not known to be, but Bestowal comes from an optional boss. Fextralife notes this achievement sometimes fails to appear. | 1 | Yes, by the general rule | All three | Inventory item, already read | High |
| Peak Physical Strength | 40 prayer beads, turned into 10 necklaces at an idol ([PowerPyx][px-beads], [Gamepressure][gp]). | Two beads need the Father's Bell Charm. | 1 loyal, with the Purification quest | Yes | 40 bead locations | Necklaces are candidate items | High |
| Ultimate Healing Gourd | 9 gourd seeds given to Emma, for 10 uses ([PowerPyx][px-seeds], [Fextralife][fx-seeds]). | The last seed is in Fountainhead Palace. | 1 loyal | Yes | 9 seed locations | Gourd uses, no candidate yet | High |
| Ashina Traveler | Visit every main area. See [Ashina Traveler](#ashina-traveler). | Needs Fountainhead Palace. | 1 loyal | Unknown | Idols found per area this run, not as proof | Trigger unknown | Medium |

### Ending achievements

See [Endings](#endings) for the steps. All four are tracked today by manual checklists plus Steam status.

| Achievement | Final requirement | Can it be missed? | Runs | Carries over | Possible detection | Confidence |
| --- | --- | --- | --- | --- | --- | --- |
| Shura | Side with Owl, then beat Emma and Isshin Ashina. | Only by refusing Owl. | 1 | Quest steps reset | Steam, with a manual list | High |
| Immortal Severance | Give Kuro only the Divine Dragon's Tears. | Only by siding with Owl. | 1 loyal | Quest steps reset | Steam, with a manual list | High |
| Purification | Give Kuro the tears and the Aromatic Flower. | At the Divine Dragon. | 1 loyal | Quest steps reset | Key items for some steps, candidate | High |
| Dragon's Homecoming | Give Kuro the tears and the Frozen Tears. | Yes, but the exact cutoff is disputed. | 1 loyal | Quest steps reset | Key items for some steps, candidate | High for the items, low for the cutoff |

### Bosses

Each needs one kill. Steam already supplies these on the account. For the selected character's current run, the save has a [flag for each main boss](research.md#boss-flags).

| Achievement | Where and what it needs | Closed by | Confidence |
| --- | --- | --- | --- |
| Man Without Equal | All 15 main bosses on one save. Sources disagree on minibosses. Needs 2 runs. | Not permanent | Low on minibosses, high on the rest |
| Gyoubu Masataka Oniwa | Ashina Outskirts. Required by the story. | Nothing | High |
| The Phantom Lady Butterfly | Hirata Estate. Optional, and needs the Young Lord's Bell Charm. | Possibly the Divine Dragon, one source | Medium |
| Genichiro Ashina | Ashina Castle roof. Required by the story. Guides place this at the roof fight, not the one in the opening. | Nothing | Medium |
| Folding Screen Monkeys | Senpou Temple, Halls of Illusion. Catch all four. Required by the story. | Nothing | High |
| Guardian Ape | Sunken Valley. Required by the story. | Nothing | High |
| Guardian Ape Immortality Severed | The second fight, in **Ashina Depths**. Finish the ape with the Mortal Blade after winning ([PowerPyx][px-ninjutsu], [Fextralife][fx-trophy], [Fandom][fd-headless]). | Nothing known, but optional | High |
| Great Shinobi - Owl | Ashina Castle roof, after refusing him. | Shura | High |
| Father Surpassed | Hirata Estate, through the Father's Bell Charm. | Shura, or the Divine Dragon without the bell | High |
| Corrupted Monk | The second monk, in Fountainhead Palace. The one in Ashina Depths does not count ([PowerPyx][px-bosses], [Gamepressure][gp]). | Shura | High |
| Gracious Gift of Tears | Beat the Divine Dragon. | Shura | High |
| Sword Saint, Isshin Ashina | Final boss of a loyal run. | Shura | High |
| Isshin Ashina | Final boss of a Shura run, straight after Emma. | Refusing Owl | High |
| Demon of Hatred | Ashina Outskirts, after the Divine Dragon. Optional ([Fextralife][fx-demon], [PowerPyx][px-lapis], [Gamepressure][gp]). | Shura, or starting New Game+ first | High |
| Great Serpent | Use Puppeteer on the rat by the Senpou Temple kite, cross to the Sunken Valley Cavern, and drop onto the serpent ([PowerPyx][px-endings], [Fextralife][fx-serpent], [Gamepressure][gp]). Fextralife and [Fandom][fd-serpent] say the other serpent cannot be killed. | Nothing known, but optional | High |
| Great Colored Carp | Feed it Truly Precious Bait at the Feeding Grounds, then check its body at the Guardian Ape's Watering Hole ([PowerPyx][px-lapis], [Fextralife][fx-carp], [Fandom][fd-carp]). | Shura | High |

Unless a row links something else, it draws on [PowerPyx][px-guide], [Fextralife][fx-trophy], and the [Steam boss guide][st-mwe]. Steam keeps an unlocked achievement. Bosses return in New Game+.

### Story and discovery

| Achievement | What it needs | Can it be missed? | Possible detection | Confidence |
| --- | --- | --- | --- | --- |
| Revered Blade | Receive Kusabimaru in the opening. | No | Steam only | High |
| Shinobi Prosthetic | Wake up at the Dilapidated Temple. | No | Steam only | High |
| Resurrection | Die and come back once. | No | Steam only | High |
| Memorial Mob | Meet a Memorial Mob merchant. Guides point to the one on Crow's Bed in Ashina Outskirts ([PowerPyx][px-guide], [Fextralife][fx-trophy]). Whether any merchant counts is unconfirmed. | Not known to be | Steam only | Medium |

Each takes one run, and only Steam tracks them today. The first three are described by [Steam's own list](research.md#achievement-catalog) and [PowerPyx][px-guide].

## Endings

All three loyal endings can be prepared in the same run. The choice is made when Kuro is given his items at the end. One run still shows only one ending, so seeing all three takes three loyal runs or a restored backup ([PowerPyx][px-endings], [Fextralife][fx-endings], [Fandom][fd-severance]).

**Shared start** — Beat Genichiro on the castle roof. Collect the Mortal Blade, the Lotus of the Palace from the Guardian Ape, and the Shelter Stone past the Corrupted Monk. Return to the roof and answer Owl.

**Shared loyal route** — Refuse and beat Owl, travel to Fountainhead Palace, beat the True Corrupted Monk and Divine Dragon, then beat Sword Saint Isshin.

| Ending | Extra steps | Last safe moment |
| --- | --- | --- |
| Shura | Side with Owl. Beat Emma, then Isshin Ashina. | Owl's question |
| Immortal Severance | None. Give Kuro the tears alone. | Owl's question |
| Purification | See below. | The bell before the Divine Dragon |
| Return | See below. | Safest before the Divine Dragon. The exact cutoff is unknown. |

### Purification

Sources agree on these steps ([PowerPyx][px-endings], [Fextralife][fx-endings], [GameSaveLab][gsl], [Fandom][fd-bell]).

1. After Genichiro, exhaust Kuro's dialogue and eavesdrop on him.
2. Talk to Emma upstairs and agree that Kuro must not die.
3. Refuse and beat Owl, then talk to Emma. She gives Tomoe's Note.
4. Talk to Emma again by the graves at the Old Grave idol.
5. At the Dilapidated Temple, eavesdrop on Emma and the Sculptor from behind the building.
6. Confront Emma to get the **Father's Bell Charm**. This is the deadline step.
7. Offer the bell at the Buddha statue and beat Owl (Father) for the Aromatic Flower.

**Conflict** — PowerPyx places steps 1 and 2 after the Owl fight. Fandom says they can come before or after. [Fextralife][fx-endings] and Fandom's bell page also require Lady Butterfly to be dead, and [GameSaveLab][gsl] says she may need to be. Beating her first is the safe advice.

### Return

This is the quest with the most steps and the most reports of stuck dialogue. Resting and travelling away usually moves it on ([PowerPyx][px-endings], [Fandom][fd-return], [Fextralife][fx-endings]).

1. Take rice from the Divine Child three times, eating each one and resting before the next.
2. Bring her a persimmon when she falls ill. She gives Rice for Kuro.
3. Give the rice to Kuro, rest, and collect the Sweet Rice Ball. Eat it, then tell the Divine Child.
4. Give her Holy Chapter: Infested. The Main Hall monk hands it over early on. Later it lies in the Temple Grounds pond, which needs diving.
5. Talk to her in the Halls of Illusion.
6. Find Holy Chapter: Dragon's Return in the cave by the Main Hall and give it to her.
7. Give her the Fresh Serpent Viscera, from killing the Great Serpent, and the Dried Serpent Viscera, from the shrine the second serpent guards.
8. Finish Kuro's incense scene and return to her for the **Frozen Tears**.

**Safe advice** — Finish every step before the Divine Dragon. [PowerPyx][px-endings], [GameSaveLab][gsl], and [Fandom][fd-return] all say so.

**Conflict — the real cutoff.** Two players in the comments on [PowerPyx's endings page][px-endings] finished later. One had stopped after giving Kuro the rice. The other still needed the Halls of Illusion talk and Dragon's Return after the Demon of Hatred, who only appears once the Divine Dragon is dead. [Fextralife][fx-endings] also puts the steps before the dragon, but says the Frozen Tears can be collected any time before the final talk with Kuro.

These reports fit a cutoff at giving Kuro the rice, since PowerPyx says he and Emma move after the dragon. That is our reading, not a confirmed rule, so confidence in the cutoff is low.

Eating the rice ball and reporting back come from PowerPyx's tested route. We could not confirm that both are strictly required.

## Man Without Equal

Every main boss must be beaten on one save, across any number of New Game+ runs. One run cannot do it, because Shura and loyal bosses exclude each other ([PowerPyx][px-guide], [Fextralife][fx-trophy], [Fandom][fd-trophy]). A [Steam guide][st-mwe] lists the same 15 bosses as our `REQUIRED_BOSSES`.

**Conflict — minibosses.** The Steam guide says they are not needed, and a [forum answer][st-mwe-memories] says the test is having every boss Memory. The author of [PowerPyx's boss guide][px-bosses] says in the comments that minibosses count "as far as I know", apart from the Headless, and some players agree. Most reported failures fit a missing ending boss instead. Beating them all is the safe advice, and they hold prayer beads anyway.

- **Three bosses have no achievement of their own.** The tracker reads the first Corrupted Monk, the Headless Ape, and Emma from the save.
- **Restored backups are a trap.** Players who fought the Shura and Purification bosses on separate copies of a save [did not get it][st-mwe-thread]. The kills must all be in the same save history.
- **Uncertain** — Whether the Great Serpent and Great Colored Carp count. The Steam guide leaves them out, and one player asks about them. They have no Memory. Getting both is the safe advice.

**Detection** — Beating a main boss gives a Memory item. Using it at an idol turns it into a Remnant ([Fandom][fd-memories]). Published lists name 14 matching pairs, which is every required boss except Emma. She is fought directly before Isshin Ashina, so his item stands in for her. Remnants survive New Game+ and [boss flags](research.md#boss-flags) do not. The tracker uses the flags for the current run, and either one for the three bosses without an achievement.

## Skills

### Height of Technique

| Tree | Unlocked by | Skills | Points | Final skill |
| --- | --- | --- | --- | --- |
| Shinobi Arts | The Sculptor, after the first skill point | 13 | 34 | Shadowrush |
| Prosthetic Arts | The Sculptor, after fitting three tools | 12 | 31 | Living Force |
| Ashina Arts | The Tengu, after his rat errand. Isshin's room later. | 7 | 18 | Ashina Cross |
| Temple Arts | The cave shrine near Senpou Temple's Main Hall | 7 | 22 | High Monk |
| Mushin Arts | See below | 3 | 20 | Shadowfall, Spiral Cloud Passage, Empowered Mortal Draw |
| **Total** | | **42** | **125** | |

Counts and costs are our sums from [PowerPyx's skill list][px-skills]. [EzzyGameStats][ez-skills] also gives 125 points, although its per-tree figures do not add up to that. [Published game data][pd-skills] has the same number of skills in each tree. The Mushin screen also shows the four older final skills. We count them once.

- **Boss and shop skills do not count.** PowerPyx says so, and players report getting the achievement without One Mind, the Shura reward ([thread][st-hot]). This includes the Shinobi Medicines, Mibu Breathing, Dragon Flash, and Sakura Dance.
- **Floating Passage is the hidden exception.** PowerPyx says it is not needed. [Fextralife][fx-spiral] and [Fandom][fd-harunaga] say Spiral Cloud Passage stays locked until it is bought from a Pot Noble for 5 Treasure Carp Scales. Spiral Cloud Passage is a tree skill, so treat Floating Passage as required. Confidence is medium.
- **Empowered Mortal Draw** needs Ashina Cross and the Mortal Blade. [Fextralife][fx-mortal] also lists Living Force, and [Fandom][fd-mortal] does not. The full set buys both anyway.
- **Attack upgrades compete for points.** The Dancing Dragon Mask spends 5 skill points for each point of attack power.
- **A skill can disappear in New Game+.** Mortal Draw and Empowered Mortal Draw lock until the Mortal Blade is found again ([Fandom][fd-ng], [Fextralife][fx-ng]). A tracker must not read that as lost progress without checking.

**Mushin Esoteric Text** — It needs the final skill of another tree first. It comes from the Tengu at the Great Serpent Shrine, Isshin in his room, or Emma after the Divine Dragon ([Fandom][fd-mushin], [Fextralife][fx-mushin]). Fandom says siding with Owl loses it for the run. The earlier chances mean a Shura player could already have it.

**Ashina Esoteric Text** — PowerPyx calls it missable. [Fandom][fd-ashina] and [Fextralife][fx-ashina] both say it appears in Isshin's room after the Divine Dragon, so only a Shura run should lose it.

**Achievement not appearing** — Several players had every skill but no achievement. The usual explanation is that Steam was offline at the time. This is anecdotal.

### Master of the Arts

Buy the last skill in any one tree. PowerPyx and Fandom agree. Fextralife says "any Combat Art", which would unlock far earlier and conflicts with them. Ashina Arts is the cheapest route PowerPyx suggests, with six skills. Fandom puts it at 16 points.

## Prosthetic upgrades

### Master of the Prosthetic

| Tool | Upgrades | Lazulite version | Lapis Lazuli |
| --- | --- | --- | --- |
| Loaded Shuriken | 5 | Yes | 2 |
| Loaded Spear | 4 | — | — |
| Loaded Axe | 3 | Yes | 3 |
| Flame Vent | 3 | Yes | 3 |
| Sabimaru | 3 | Yes | 2 |
| Shinobi Firecracker | 3 | — | — |
| Loaded Umbrella | 3 | — | — |
| Mist Raven | 2 | — | — |
| Divine Abduction | 2 | — | — |
| Finger Whistle | 2 | — | — |
| **Total** | **30** | **4** | **10** |

Upgrade counts agree across [PowerPyx][px-guide], [Fextralife][fx-tools], [Fandom][fd-tools], and [published game data][pd-weapons]. Lapis Lazuli costs agree across [Fextralife][fx-lapis] and [Fandom][fd-lapis]. PowerPyx leaves the cost off Lazulite Sacred Flame but gives the same total of 10.

**Before upgrading** — Beat Gyoubu and give the Mechanical Barrel to the Sculptor ([Fextralife][fx-upgrades], [Gamepressure][gp], [Fandom][fd-barrel]).

**One-off materials**, each needed for one upgrade:

| Material | For | Where |
| --- | --- | --- |
| Phantom Kunai | Phantom Kunai | Anayama the Peddler, 3,000 sen. Later in the Offering Box ([Fandom][fd-kunai]). |
| Pine Resin Ember | Okinaga's Flame Vent | A roof in Mibu Village ([Fandom][fd-ember]). |
| Malcontent's Ring | Malcontent | The Shichimen Warrior in the Guardian Ape's Burrow, once the Headless Ape is severed ([Fandom][fd-ring]). |

The [farming research](farming.md#one-off-materials) found the same places in two videos and on Fextralife, so confidence is now high. Nobody says any of the three can be missed.

Adding up the 30 upgrades on Fextralife's tool pages gives **91 Scrap Iron**, which matches PowerPyx and Fandom. Fextralife's own summary says 88. The total is 35,700 sen. [Every total, and where sources differ](farming.md#what-the-30-upgrades-need).

### Lazuline Upgrade

Any one Lazulite upgrade counts. The Shuriken and Sabimaru are cheapest at 2 Lapis Lazuli. All earlier upgrades on that path are needed first. One loyal run is enough.

### Where Lapis Lazuli comes from

Up to six per loyal run and none in a Shura run ([PowerPyx][px-lapis], [Fextralife][fx-lapis], [Fandom][fd-lapis], [GameWith][gw-lapis]).

| Source | Amount | Scales |
| --- | --- | --- |
| Shichimen Warrior in Fountainhead Palace | 1 | — |
| Demon of Hatred | 2 | — |
| Pot Noble shop | 2 | 6 each |
| Pot Noble's reward after the carp takes the bait | 1 | Some spending first |

Ten needs at least two loyal runs. Any split works, such as 6 + 4 or 5 + 5, with at most six from each run. Leaving a run with four or five still allows the full set in two, because the rest can come from the next loyal run.

### How many Treasure Carp Scales are needed

The [research page](research.md#scale-and-lapis-lazuli-flags) lists the save flag for every scale and Lapis Lazuli.

A run holds [42 scales][px-scales] ([Fextralife][fx-scales] and [Fandom][fd-scales] agree). PowerPyx says only the four from feeding the carp can be missed, although Fandom says they can be taken from the attendant's body. Buying one of everything costs 40.

**No achievement asks for 42.** Scales matter only as money for Lapis Lazuli and Floating Passage. These totals are our arithmetic from the published prices, for all 10 Lapis Lazuli over two loyal runs.

| Plan | Lapis Lazuli only | With Floating Passage |
| --- | --- | --- |
| Beat the Demon of Hatred in both runs. Buy two Lapis Lazuli in one run and one in the other. | 18 | 23 |
| Beat the Demon of Hatred in one run. Buy two Lapis Lazuli in each. | 24 | 29 |

**What these plans assume**

- Koremori sells both Lapis Lazuli at 6 scales each before the carp is fed. [Fextralife][fx-koremori] and Fandom list them in his stock. PowerPyx's guide only has them on sale afterwards.
- Buying two from him, for 12 scales, is enough to earn his bait and the free Lapis Lazuli.
- Floating Passage costs 5 more, from Harunaga.

**PowerPyx's order costs 19 in one run.** It spends 7 with Harunaga for the bait, then 12 on two Lapis Lazuli ([PowerPyx][px-lapis]). Floating Passage can be part of the first 7. Following it in both runs costs 38. Having 19 scales to spend in each run is the safe advice, and covers every plan here.

**Conflict — the bait.** The spending needed is reported as 6 ([GameWith][gw-lapis]), 7 with Harunaga ([PowerPyx][px-lapis]), 7 with Koremori ([Fextralife][fx-bait]), or 6 for Harunaga and 9 for Koremori ([Fandom][fd-bait]). Fandom's Harunaga page also says 9 in one place. The plans above work with any of these. **18 may not be the true minimum.** If Koremori's bait costs 6 or 7, buying one Lapis Lazuli and earning the free one in both runs could bring it down to 12 or 14.

**One Pot Noble only** — Feeding one noble's bait removes the other. The survivor takes over the other's stock, so nothing sold is lost.

## Ashina Traveler

[PowerPyx][px-guide] lists nine areas and says one visit to each is enough. Not every idol is needed.

Ashina Reservoir · Ashina Outskirts · Hirata Estate · Ashina Castle · Abandoned Dungeon · Senpou Temple · Sunken Valley · Ashina Depths · Fountainhead Palace

- Fountainhead Palace is the one players miss, because it needs a loyal run.
- [Fextralife][fx-locations] lists 12 locations. The extra three are the Dilapidated Temple, Sunken Valley Passage, and Mibu Village, which the normal route passes through or which sit inside the areas above.
- [Fandom][fd-trophy] says the second Hirata Estate visit is not needed. This is one source.
- Hirata Estate is optional, so a player who skips the Young Lord's Bell Charm could miss this without noticing.
- No source says what the game checks, or whether visits add up across runs. Confidence in the exact list is medium.

**Detection** — No item records a visit. Speedrun tools read idol and boss flags from the running game, such as [SoulSplitter's boss list][ss-boss]. We have since found the [boss flags](research.md#boss-flags) and the [idol flags](research.md#idol-flags) in the save. The This Run section shows which idols were found in each area. A player can visit an area without lighting an idol, and nothing shows what the achievement checks, so Steam remains the only proof.

## Collectibles

**Prayer beads** — 40, in groups of four. The tracker shows locations. It does not show whether beads were used at an idol, which is what the achievement needs. Ten necklace items are candidates for that. Missed castle and outskirts minibosses mostly move to the Offering Box. The two beads behind the Father's Bell Charm do not, according to [Fandom][fd-bell] alone. Missed beads can be collected in a later run, and collected ones are replaced ([Fextralife][fx-beads], [Fandom][fd-beads]).

**Gourd seeds** — 9. [Fextralife][fx-seeds] and [Fandom][fd-seed] list the same nine sources, which match ours. [PowerPyx][px-seeds] also counts nine. Seeds can also reach the Offering Box. The last one is in Fountainhead Palace. Fandom says Emma cannot take seeds after the player sides with Owl.

**Prosthetic tools** — 10, matching our list. **Conflict:** PowerPyx says the Loaded Spear's part is lost after the Divine Dragon. [Fandom][fd-horn] says it moves to the Offering Box for 2,800 sen. PowerPyx's own introduction also says no tool can be missed. Three tools are in Hirata Estate, which Fandom says closes without the Young Lord's Bell Charm.

## Discrepancies in the app

[PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23) fixed findings 1 to 10 and 12. Finding 11 is left out because its confidence is low. It stays on the live-check list. The "Before" column describes the app before that change.

| # | Where | Before | What the sources say | Confidence |
| --- | --- | --- | --- | --- |
| 1 | [Quantity targets](../../sekiro_tracker/quantity_targets.py), Lapis Lazuli | Complete when 10 are held at once | 10 is the right total across all upgrades. A run gives at most 6, and spending any lowers the count, so a finished player shows 0 of 10. | High |
| 2 | Quantity targets, Treasure Carp Scale | Complete when 42 are held at once | 42 is how many exist in a run, not a requirement. Our plans spend 18 to 29 across two runs, and PowerPyx's order spends 19 in one. Any purchase undoes progress. | High |
| 3 | [Boss list](../../sekiro_tracker/boss_map.py), Guardian Ape (Mortal Blade) | Region is Sunken Valley | The kill happens in the second fight, in Ashina Depths. | High |
| 4 | Boss list, Great Shinobi Owl, Owl (Father), Demon of Hatred, Great Colored Carp | No Shura warning | All four are closed in a Shura run, like the bosses already marked. | High |
| 5 | Boss list, Great Serpent | "Needs Mortal Blade and Puppeteer Ninjutsu" | Sources name only Puppeteer. No source we read asks for the Mortal Blade. | Medium |
| 6 | Boss list, Owl (Father) | "Needs Father's Bell Charm" | True, but it leaves out the Divine Dragon deadline. | High |
| 7 | [Ending lists](../../sekiro_tracker/endings.py), Purification and Return | No step for refusing Owl | Both need it. Only Immortal Severance lists it. | High |
| 8 | Ending lists, Purification | Starts the quest at Tomoe's Note | Leaves out agreeing with Emma, eavesdropping at the temple, the Divine Dragon, and the deadline. | High |
| 9 | Ending lists, Return | No rice step and no deadline | Leaves out taking rice three times, and the advice to finish before the Divine Dragon. | High for the rice, low for the exact cutoff |
| 10 | Ending lists, Immortal Severance | No Divine Dragon step | It supplies the tears the last step uses. | High |
| 11 | Ending lists, Shura | Does not list the Mortal Blade | Fandom's [Mortal Blade page][fd-blade] says Owl's scene needs it. Its Shura page and Fextralife list only the other two items. | Low |
| 12 | Ending lists, Return | "Recieved Frozen Tears" | Spelling. | — |

**Also added to Return** — Steps for giving Kuro the rice and resting, giving Holy Chapter: Infested to the Divine Child, and finishing Kuro's incense scene. The checklist had none of these, only one for collecting the chapter. Eating the rice ball and reporting back is one step, and it is not confirmed as required.

**Also added to the loyal endings** — A step for beating the True Corrupted Monk before the Divine Dragon, in Return, Purification, and Immortal Severance. Immortal Severance also gets a step for beating Owl, because its existing step only covers the choice.

**Purification order** — The app's checklist puts Kuro's and Emma's steps after the Owl fight. That is PowerPyx's order, and the [Steam boss guide][st-mwe] uses it too.

**No discrepancy** — All ten upgrade counts in [prosthetic_map.py](../../sekiro_tracker/prosthetic_map.py), the 15 main bosses, 40 beads, 9 seeds, 10 tools, and 3 ninjutsu match the sources.

A possible later measure for finding 1 is the Lapis Lazuli still needed, which is the cost of the Lazulite upgrades not yet owned minus what is held. That never goes backwards when the player spends.

## Candidate IDs

**Only the [Memories and Remnants](research.md#boss-flags) and the [tree skills](research.md#skills) have been checked, on public saves.** The rest are not confirmed on a real save. They come from two public projects, Paramdex and the Sekiro Save Editor. Both take their IDs from the game's files, so agreement between them is not independent proof.

| Kind | Paramdex | Sekiro Save Editor | What rests on one source |
| --- | --- | --- | --- |
| Goods | [Same IDs][pd-goods], with translated developer labels such as "Boss Soul_Butterfly" | [Same IDs][al-goods], with in-game names such as "Memory: Lady Butterfly" | The in-game names. We matched the labels by meaning. |
| Upgrades, stored as weapons | [Same four IDs][pd-weapons], described by effect and level | [Same four IDs][al-weapons], with in-game names | The in-game names |
| Skills, stored as weapons | [The same 48 IDs][pd-weapons], with developer labels | [The same 48 IDs][al-weapons], with in-game names | The in-game names |
| Skill trees and learned skills | [A separate skill list][pd-skills] | Nothing | All of it. Only Paramdex has this list. |

| What | Candidate | Would show |
| --- | --- | --- |
| Lazulite upgrades | Weapon 70500, 72300, 73300, 75300 | Lapis Lazuli still needed, Lazuline Upgrade |
| Prayer necklaces | Goods 4100 to 4109 | Beads actually used |
| Boss Memories and Remnants | Goods 5200 to 5213 and 5300 to 5313 | Main boss kills for this character |
| Floating Passage Text | Goods 2461 | The hidden skill step |
| Quest items | Goods 9011 Father's Bell Charm, 2503 Aromatic Flower, 9091 Frozen Tears | Whether an ending is safe before the Divine Dragon |
| Tree skills | 42 of the 48 weapon entries from 200000 to 660800 | Learned skills. The other six are not in any tree: Shinobi Medicine ranks 1 to 3 (640200 to 640400), A Beast's Karma (650400), Breath of Life: Shadow (660100), and Breath of Nature: Shadow (660300). |

Quest items can leave the inventory once used, so a missing one does not prove the step is undone. Our reader already searches the inventory, key items, and storage for goods.

## What still needs a live check

Follow the [research protocol](research.md#verify-a-candidate-mapping). These all need the Windows desktop.

1. Does buying an upgrade add a new item and keep the old one? Does the Lapis Lazuli count drop by the listed cost?
2. Partly answered on [public saves](research.md#skills). A learned skill is an entry. Still open: does Empowered Mortal Draw vanish in New Game+?
3. Answered on [public saves](research.md#boss-flags). Remnants survive New Game+ and use matching IDs. Still open: does an unused Memory survive?
4. Do necklaces appear when beads are used?
5. Is Spiral Cloud Passage locked without Floating Passage?
6. Which item IDs do the Father's Bell Charm, Aromatic Flower, and Frozen Tears use, and when do they leave?
7. Partly answered on public saves for [bosses](research.md#boss-flags) and [idols](research.md#idol-flags). Still open: what Ashina Traveler checks, and the same flags on the owner's PC.
8. Does Owl (Father) stay available after the Divine Dragon when the bell is held?
9. Which Return steps still work after the Divine Dragon? Test once with the rice already given to Kuro, and once without.
10. How many scales must be spent with each Pot Noble before he gives the bait, and does Koremori sell Lapis Lazuli before then?
11. Does Owl's scene on the roof need the Mortal Blade?

**Least certain claims** — the exact Return cutoff, whether minibosses, the serpent, or the carp count for Man Without Equal, the exact Ashina Traveler list, Floating Passage for Height of Technique, which merchants count for Memorial Mob, Hirata Estate closing after the Divine Dragon, the Mortal Blade for Owl's scene, and the scales needed for the bait, which also decides the smallest total.

## Proposed follow-up cards

In recommended order. Cards 1, 2, and 5 are merged as described, and so is part of card 7. The rest are options for the owner.

| # | Card | Desktop? | Owner decision? |
| --- | --- | --- | --- |
| 1 | **Correct the boss notes and ending lists.** Merged in [PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23). | No | Answered. Warnings are light, with details on request. |
| 2 | **Replace the two material targets** (H04). Merged as held amounts in [PR #23](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/23). Showing the Lapis Lazuli still needed for upgrades is still proposed. | To confirm on a real save | Answered for the held amounts. |
| 3 | **One live session to confirm IDs** for upgrades, skills, Memories, necklaces, and quest items. It can share a visit with the [M2.2a checks](character-identity.md#live-windows-checks). | Yes | No |
| 4 | **Show missing skills**, with points left and the Floating Passage warning. | After card 3 | No |
| 5 | **Show boss kills for the selected character.** Merged in [PR #24](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/24), using boss flags. It replaces all three manual ticks. | To confirm on a real save | Answered. No manual ticks remain. |
| 6 | **Warn before the roof and the Divine Dragon** when quest items are missing. The current warnings do not read the save. | After card 3 | Yes. How certain a warning must be. |
| 7 | **Track areas for Ashina Traveler.** Areas and idols for the current run were merged in [PR #25](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/25). Linking them to the achievement needs its trigger first. | To find the trigger | No |

**Question for the owner** — Should optional goals be tracked apart from achievements? This is [still open](decisions.md#owner-choices-still-open). The owner has decided that the 42 scales stay as a reference beside the held count. The question still covers the Dancing Dragon Mask, and boss and shop skills. None of these is needed for an achievement, apart from Floating Passage. Minibosses belong there too if a later check shows they do not count. We suggest keeping them out of achievement progress either way.

[px-guide]: https://www.powerpyx.com/sekiro-shadows-die-twice-trophy-guide-roadmap/
[px-endings]: https://www.powerpyx.com/sekiro-shadows-die-twice-how-to-get-all-endings/
[px-lapis]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-lapis-lazuli-locations/
[px-scales]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-treasure-carp-scale-locations/
[px-skills]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-combat-styles-skills-locations/
[px-bosses]: https://www.powerpyx.com/sekiro-shadows-die-twice-boss-guide-all-bosses/
[px-beads]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-prayer-bead-locations/
[px-seeds]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-gourd-seed-locations/
[px-ninjutsu]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-ninjutsu-locations/
[fx-trophy]: https://sekiroshadowsdietwice.wiki.fextralife.com/Trophy_and_Achievement_Guide
[fx-endings]: https://sekiroshadowsdietwice.wiki.fextralife.com/Endings
[fx-ng]: https://sekiroshadowsdietwice.wiki.fextralife.com/New_Game_Plus
[fx-lapis]: https://sekiroshadowsdietwice.wiki.fextralife.com/Lapis_Lazuli
[fx-scales]: https://sekiroshadowsdietwice.wiki.fextralife.com/Treasure_Carp_Scale
[fx-tools]: https://sekiroshadowsdietwice.wiki.fextralife.com/Prosthetic_Tools
[fx-upgrades]: https://sekiroshadowsdietwice.wiki.fextralife.com/Prosthetic_Tool_Upgrades
[fx-spiral]: https://sekiroshadowsdietwice.wiki.fextralife.com/Spiral_Cloud_Passage
[fx-mortal]: https://sekiroshadowsdietwice.wiki.fextralife.com/Empowered_Mortal_Draw
[fx-mushin]: https://sekiroshadowsdietwice.wiki.fextralife.com/Mushin_Esoteric_Text
[fx-ashina]: https://sekiroshadowsdietwice.wiki.fextralife.com/Ashina_Esoteric_Text
[fx-bestowal]: https://sekiroshadowsdietwice.wiki.fextralife.com/Bestowal_Ninjutsu
[fx-demon]: https://sekiroshadowsdietwice.wiki.fextralife.com/Demon_of_Hatred
[fx-serpent]: https://sekiroshadowsdietwice.wiki.fextralife.com/Great_Serpent
[fx-locations]: https://sekiroshadowsdietwice.wiki.fextralife.com/Locations
[fx-beads]: https://sekiroshadowsdietwice.wiki.fextralife.com/Prayer_Beads
[fx-seeds]: https://sekiroshadowsdietwice.wiki.fextralife.com/Gourd_Seed
[fx-carp]: https://sekiroshadowsdietwice.wiki.fextralife.com/Great_Colored_Carp
[fx-bait]: https://sekiroshadowsdietwice.wiki.fextralife.com/Truly_Precious_Bait
[fx-koremori]: https://sekiroshadowsdietwice.wiki.fextralife.com/Pot_Noble_Koremori
[fd-trophy]: https://sekiro.fandom.com/wiki/Trophies
[fd-shura]: https://sekiro.fandom.com/wiki/Ending_1:_Shura
[fd-severance]: https://sekiro.fandom.com/wiki/Ending_2:_Immortal_Severance
[fd-return]: https://sekiro.fandom.com/wiki/Ending_4:_Return
[fd-bell]: https://sekiro.fandom.com/wiki/Father%27s_Bell_Charm
[fd-young-bell]: https://sekiro.fandom.com/wiki/Young_Lord%27s_Bell_Charm
[fd-box]: https://sekiro.fandom.com/wiki/Offering_Box
[fd-blade]: https://sekiro.fandom.com/wiki/Mortal_Blade
[fd-ng]: https://sekiro.fandom.com/wiki/New_Game_Plus
[fd-lapis]: https://sekiro.fandom.com/wiki/Lapis_Lazuli
[fd-scales]: https://sekiro.fandom.com/wiki/Treasure_Carp_Scale
[fd-bait]: https://sekiro.fandom.com/wiki/Truly_Precious_Bait
[fd-harunaga]: https://sekiro.fandom.com/wiki/Pot_Noble_Harunaga
[fd-carp]: https://sekiro.fandom.com/wiki/Great_Coloured_Carp
[fd-serpent]: https://sekiro.fandom.com/wiki/Great_Serpent
[fd-headless]: https://sekiro.fandom.com/wiki/Headless_Ape
[fd-memories]: https://sekiro.fandom.com/wiki/Memories
[fd-tools]: https://sekiro.fandom.com/wiki/Category:Prosthetic_Tools
[fd-barrel]: https://sekiro.fandom.com/wiki/Mechanical_Barrel
[fd-kunai]: https://sekiro.fandom.com/wiki/Phantom_Kunai_(Upgrade_Material)
[fd-ember]: https://sekiro.fandom.com/wiki/Pine_Resin_Ember
[fd-ring]: https://sekiro.fandom.com/wiki/Malcontent%27s_Ring
[fd-horn]: https://sekiro.fandom.com/wiki/Gyoubu%27s_Broken_Horn
[fd-mortal]: https://sekiro.fandom.com/wiki/Empowered_Mortal_Draw
[fd-mushin]: https://sekiro.fandom.com/wiki/Mushin_Esoteric_Text
[fd-ashina]: https://sekiro.fandom.com/wiki/Ashina_Esoteric_Text
[fd-beads]: https://sekiro.fandom.com/wiki/Prayer_Bead
[fd-seed]: https://sekiro.fandom.com/wiki/Gourd_Seed
[gw-lapis]: https://gamewith.net/sekiro/article/show/8633
[gsl]: https://gamesavelab.com/sekiro-shadows-die-twice/guides/missable-achievements-and-endings/
[gp]: https://www.gamepressure.com/sekiro-shadows-die-twice/trophy-list/z8c032
[ez-dragon]: https://ezzygamestats.com/games/digital-games/2019-games/sekiro-shadows-die-twice/guides/things-to-do-before-divine-dragon.html
[ez-skills]: https://ezzygamestats.com/games/digital-games/2019-games/sekiro-shadows-die-twice/guides/all-sekiro-skills-db-guide.html
[st-mwe]: https://steamcommunity.com/sharedfiles/filedetails/?id=2771103177
[st-mwe-thread]: https://steamcommunity.com/app/814380/discussions/0/1815422173042274857/
[st-mwe-memories]: https://steamcommunity.com/app/814380/discussions/0/1646544348829230304/
[st-hot]: https://steamcommunity.com/app/814380/discussions/0/1771511442685174183/
[pd-goods]: https://github.com/soulsmods/Paramdex/blob/ff7245e524329bc3eab00036723d2bd53384cedf/SDT/Names/EquipParamGoods.txt
[pd-weapons]: https://github.com/soulsmods/Paramdex/blob/ff7245e524329bc3eab00036723d2bd53384cedf/SDT/Names/EquipParamWeapon.txt
[pd-skills]: https://github.com/soulsmods/Paramdex/blob/ff7245e524329bc3eab00036723d2bd53384cedf/SDT/Names/SkillParam.txt
[al-goods]: https://github.com/alfizari/Sekiro-Save-Editor/blob/b9b80e41bd94efe08cf6fc2613a6aae6e590720d/goods.json
[al-weapons]: https://github.com/alfizari/Sekiro-Save-Editor/blob/b9b80e41bd94efe08cf6fc2613a6aae6e590720d/weapons.json
[ss-boss]: https://github.com/FrankvdStam/SoulSplitter/blob/aeb7cbee11ffd3c0bcf3bf5eac4a861b267b5db4/src/SoulMemory/Sekiro/Boss.cs

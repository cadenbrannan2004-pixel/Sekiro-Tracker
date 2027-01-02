# Tips and where they come from

Every tip in the app was checked against several guides on 2026-12-30, and the owner approved that wording the same day. The text was shortened on 2027-01-01 in [PR #48](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/48), which the owner also approved. **None of it has been checked in the game.** The app's own files hold the current text. This page keeps the verdicts and sources behind it.

## How to read a verdict

- **Confirmed:** two or more sources agree.
- **One source:** only one source says it, so the app doesn't sound certain.
- **Disputed:** sources disagree. The app gives the safe advice and says guides don't agree.
- **Wrong:** the old text had the wrong name, place, type, or timing.
- **Check in game:** only playing can settle it.

Guides copy each other, so two sources agreeing is weaker than it looks. The most independent source is the [randomizer's item notes][notes], which come from the game's data. Samurai Gamers and Hold To Reset have some mistakes, so nothing rests on them alone. Fextralife, IGN, and Game8 couldn't be read. The app's wording is ours.

## Rules for changing a tip

- **Keep saved IDs.** Ending steps, bosses, and areas have IDs that never change with the text. Players' ticks are saved under the step ID.
- **Use one name everywhere.** Bead regions come from one list in [bead_map.py](../../sekiro_tracker/bead_map.py), which also sets their order on the page. A region that isn't on it stops the app from starting.
- **Say it once.** The full list of what siding with Owl costs appears once, in the story choice on This Run. The other warnings in [route_warnings.py](../../sekiro_tracker/route_warnings.py) say it in a few words.
- **Keep spoilers in opened text.** Regions say "First Invasion", "Final Invasion", and "Second Visit", which don't say what happens.

## Still disputed

The owner hasn't settled any of these.

| Question | What the sources say | How to settle it |
| --- | --- | --- |
| Can you fight Owl (Father) after the Divine Dragon if you have the bell? | Yes: [PowerPyx][px-1], who tested it, and [Fandom on the bell][fd-2]. No: [Fandom on the ending][fd-3] and [Gamepressure][gp-1]. | Keep a save with the bell and Owl (Father) alive, beat the dragon, then offer the bell |
| When does the Return ending close? | Before the dragon: [PowerPyx][px-1], [Fandom][fd-4], [Gamepressure][gp-2] and [GameSaveLab][gsl-1]. [GameWith][gw-1] collects the Frozen Tears after it, right before the last fight. Two players in PowerPyx's comments also finished late. | Leave one Divine Child step undone, beat the dragon, then try to finish |
| Do you have to beat Lady Butterfly before the bell works? | Yes: [Fandom][fd-2] and the [item notes][notes]. Maybe: [GameSaveLab][gsl-1]. [PowerPyx][px-1] and [Gamepressure][gp-1] don't mention it. | Try the bell with Lady Butterfly still alive |
| Does Owl wait for you to have the Mortal Blade? | Yes: [Fandom][fd-5], [Fandom on the Offering Box][fd-1] and the [item notes][notes]. [Gamepressure][gp-3] says all of Kuro's items. [PowerPyx][px-1] and [Fandom on Shura][fd-6] leave the Blade out. | Go to the roof with the Lotus and the Shelter Stone but no Blade |
| When do you listen in on Kuro for Purification? | After Owl: [PowerPyx][px-1], [Gamepressure][gp-1] and [Hold To Reset][hr-1]. Before or after: [Fandom][fd-2]. | Try to listen in before the Owl fight |
| Do you have to eat the rice ball and tell the Divine Child? | [PowerPyx][px-1] and [Gamepressure][gp-2] include it. Neither shows it's required. | Skip it and see if she still asks for the Viscera |
| What does the last menu call the flower? | Guides use both Everblossom and Aromatic Flower, for example [PowerPyx][px-1] and [Gamepressure][gp-1]. | Read the final menu with Kuro |
| How do the castle idols come back after the invasion? | Touch each one again: [Gamepressure][gp-4] and [Samurai Gamers][sg-1]. Beat the bosses first: [GameWith][gw-2]. | Touch one before and after beating the castle bosses |
| Can you light Near Secret Passage before the dragon? | [Gamepressure][gp-2] calls it an end-of-game idol. [PowerPyx][px-2] and [Samurai Gamers][sg-2] only reach it then. | Look for it before the dragon |
| Is the Great Serpent there before it attacks you in Sunken Valley? | No, says [Gamepressure][gp-5]. The other guides don't say. | Take the kite route before visiting Sunken Valley |
| Where does the Great Colored Carp achievement appear? | On picking up the whisker, says [PowerPyx][px-3]. No second source. | Watch for it when you feed the carp and when you pick up the whisker |
| Can you still get the attendant's scales after poisoning the carp? | No: [PowerPyx][px-4]. Yes, from his body: [Fandom][fd-7] and the [item notes][notes]. | Poison the carp early, then go back to him |
| How many scales does Truly Precious Bait take? | 6: [GameWith][gw-3] and [Fandom][fd-8] for Harunaga. 7: [PowerPyx][px-3]. 9: Fandom for Koremori. The app doesn't give a number, so nothing needs to change. | Count your scales before and after |
| Is Shigekichi in Ashina Outskirts or Ashina Castle? | Outskirts: [Fandom][fd-9] and the [item notes][notes]. Castle: [Gamepressure][gp-6]. [PowerPyx][px-5] uses both. | See which area name shows when you walk to him |

## What changed and why

### Ending checklist · Return

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| Defeated Genichiro, Way of Tomoe (rooftop) | Wrong | [PowerPyx][px-2], [Gamepressure][gp-2], [GameWith][gw-4], [Samurai Gamers][sg-1] | Guides use the name Genichiro, Way of Tomoe for the later fight right before the Sword Saint. A player could tick this at the wrong time. |
| Collected Holy Chapter: Infested, Lotus of the Palace, Shelter Stone, and Mortal Blade | Confirmed | [PowerPyx][px-1], [Fandom][fd-4], [Gamepressure][gp-7] | Says where each one is. The Holy Chapter moves to the step where you hand it over. |
| Refused Owl on the castle roof and defeated him | Confirmed | [PowerPyx][px-1], [Fandom][fd-4], [Gamepressure][gp-2], [GameWith][gw-5] | Clearer as an instruction, same meaning. |
| Took Rice from the Divine Child three times, eating each one and resting before the next | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [GameWith][gw-1], [Fandom][fd-10] | Tells the player why the resting matters. Hold To Reset and Fandom say giving the rice to an old woman also works. |
| Gave the Divine Child the Persimmon and acquired Kuro's Rice | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [Fandom][fd-10], [GameWith][gw-1] | Says where to buy it, and uses the item's real name, Rice for Kuro. |
| Gave Kuro the rice, then rested | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [Fandom][fd-10] | Clearer as an instruction, same meaning. |
| Acquired Sweet Rice Balls from Kuro | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [Fandom][fd-10] | Also removes a stray space at the end. |
| Ate a Sweet Rice Ball, then told the Divine Child about it | Confirmed. **Check in game** | [PowerPyx][px-1], [Gamepressure][gp-2] | Both guides include this step. Neither shows that it's required, so the warning should keep saying so. |
| Gave Holy Chapter: Infested to the Divine Child | Confirmed | [PowerPyx][px-1], [Hold To Reset][hr-1], [Fandom][fd-10], [Gamepressure][gp-2] | The app never says where to find it. Sources differ on when it moves: after Genichiro (PowerPyx, Hold To Reset) or after asking Isshin about the Mortal Blade (Fandom, the item notes). |
| Spoke to the Divine Child in Illusory Hall | Wrong | [PowerPyx][px-1], [Gamepressure][gp-2], [GameWith][gw-1], [Fandom][fd-10] | The place is called the Halls of Illusion. This also explains how to get there. |
| Acquired Holy Chapter: Dragon's Return and gave it to Divine Child | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [GameWith][gw-1], [Fandom][fd-10] | Says where it is. |
| Collected both Serpent Viscera and gave it to Divine Child | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [GameWith][gw-1], [Fandom][fd-10] | Two items in two places, so "it" is confusing. Fandom describes ways to get the dried one without Puppeteer, but every guide uses it. |
| Finished Kuro's incense scene in his room | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-7] | PowerPyx puts it here. Gamepressure shows you can do it earlier, because it also opens Fountainhead Palace. |
| Received Frozen Tears from Divine Child | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [GameWith][gw-1] | The locked door looks like a bug if nobody warns you. |
| Defeated the True Corrupted Monk in Fountainhead Palace | Confirmed | [PowerPyx][px-2], [Gamepressure][gp-2] | The app never says how to get to the palace. |
| Defeated the Divine Dragon | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2] | Puts the deadline where the player will see it. |
| Defeated Isshin, the Sword Saint | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2] | The two fights are back to back. |
| Gave Kuro the Frozen Tears and Divine Dragon Tears | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-2], [GameWith][gw-5], [Fandom][fd-4] | Uses the item's real name. |

### Ending checklist · Purification

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| Defeated Genichiro, Way of Tomoe (rooftop) | Wrong | [PowerPyx][px-2], [Gamepressure][gp-2], [GameWith][gw-4], [Samurai Gamers][sg-1] | Same naming problem as in Return. |
| Collected Lotus of the Palace, Shelter Stone, and Mortal Blade | Confirmed | [PowerPyx][px-1], [Fandom][fd-3], [Gamepressure][gp-7] | Says where each one is. |
| Refused Owl on the castle roof and defeated him | Confirmed | [PowerPyx][px-1], [Fandom][fd-3], [Gamepressure][gp-1], [GameWith][gw-5] | Clearer as an instruction, same meaning. |
| Finished Kuro's dialogue in his room, then eavesdropped on him | Disputed. **Check in game** | [PowerPyx][px-1], [Gamepressure][gp-1], [Hold To Reset][hr-1], [Fandom][fd-2], [Fandom][fd-3] | The step is right. The order is disputed: PowerPyx, Gamepressure and Hold To Reset do it after Owl. Fandom says before or after both work. |
| Talked to Emma upstairs and agreed that Kuro must not die | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-1], [Fandom][fd-2] | Resting first makes her appear. The order is disputed in the same way as the step above. |
| Obtained Tomoe's Note and speak to Emma at the Old Grave Idol | Confirmed | [Gamepressure][gp-1], [Fandom][fd-3], [PowerPyx][px-1] | Fixes the mixed tense. PowerPyx gives the same visits without naming the note. |
| Eavesdropped on Emma and the Sculptor from behind the Dilapidated Temple | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-1], [Fandom][fd-3], [Hold To Reset][hr-1] | Clearer as an instruction, same meaning. |
| Obtained Father's Bell Charm and Defeated Owl (Father) | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-1], [Fandom][fd-2], [Hold To Reset][hr-1] | The bell is the real deadline, but today it shares a tick with the fight after it. The new step needs a new ID so saved ticks still line up. |
| Defeated the True Corrupted Monk in Fountainhead Palace | Confirmed | [PowerPyx][px-2], [Gamepressure][gp-1] | Same as Return. |
| Defeated the Divine Dragon | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-1] | Matches the other steps. |
| Defeated Isshin, the Sword Saint | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-1] | Same as Return. |
| Gave Kuro Aromatic Flower and Divine Dragon's Tears | Confirmed. **Check in game** | [PowerPyx][px-1], [Gamepressure][gp-1], [GameWith][gw-5] | Guides use both names for the same flower. The last menu is reported as saying Everblossom, so check that in the game. |

### Ending checklist · Immortal Severance

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| Defeated Genichiro, Way of Tomoe (rooftop) | Wrong | [PowerPyx][px-2], [Gamepressure][gp-2], [GameWith][gw-4], [Samurai Gamers][sg-1] | Same naming problem as in Return. |
| Collected Lotus of the Palace, Shelter Stone, and Mortal Blade | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-8], [Gamepressure][gp-7] | Says where each one is. |
| Speak to Owl and chose to stay loyal to Kuro | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-8], [GameWith][gw-5] | Fixes the mixed tense. |
| Defeated Owl on the castle roof | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-8] | Clearer as an instruction, same meaning. |
| Defeated the True Corrupted Monk in Fountainhead Palace | Confirmed | [PowerPyx][px-2], [Gamepressure][gp-8] | Same as Return. |
| Defeated the Divine Dragon | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-8] | Matches the other steps. |
| Defeated Isshin, the Sword Saint | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-8] | Same as Return. |
| Gave Kuro only the Divine Dragon Tears | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-8], [GameWith][gw-5] | Uses the item's real name. |

### Ending checklist · Shura

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| Defeated Genichiro, Way of Tomoe (rooftop) | Wrong | [PowerPyx][px-2], [Gamepressure][gp-2], [GameWith][gw-4], [Samurai Gamers][sg-1] | Worse here, because the fight guides call Way of Tomoe never happens on this route. |
| Collected Lotus of the Palace and Shelter Stone | Disputed. **Check in game** | [Fandom][fd-6], [PowerPyx][px-1], [Hold To Reset][hr-1], [Fandom][fd-5], [Fandom][fd-1], [Item notes][notes], [Gamepressure][gp-3] | Fandom's Shura page and PowerPyx name only the first two bosses or items. Hold To Reset names only the Lotus. Fandom's Mortal Blade and Offering Box pages and the item notes also need the Blade. Gamepressure says all of Kuro's items. Getting the Blade costs nothing. |
| Spoke to Owl and chose the Shura path through the Iron Code | Confirmed | [PowerPyx][px-1], [Fandom][fd-6], [Gamepressure][gp-3], [GameWith][gw-5] | Matches the choice the player sees. |
| Defeated Emma and Isshin Ashina | Confirmed | [PowerPyx][px-1], [Fandom][fd-6], [Gamepressure][gp-3] | The lack of a break is easy to miss. |

### Story warnings

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| **Owl choice, on bosses you need to stay loyal for.** Siding with Owl on the castle roof ends the run at the Shura ending, without this boss. That run gives up Fountainhead Palace, the other three endings, every Lapis Lazuli and seven boss achievements in all… | Confirmed | [PowerPyx][px-6], [PowerPyx][px-3], [GameSaveLab][gsl-1], [Fandom][fd-11], [Gamepressure][gp-3] | Everything in it is right. It leaves out the seed and the beads. Eight is our count: two in the second Hirata Estate, three in Fountainhead Palace and three after the Divine Dragon. |
| **Emma and Isshin Ashina.** You only fight this boss if you side with Owl on the castle roof, which ends the run at the Shura ending. That gives up… | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-3], [GameWith][gw-5] | Same facts, plainer. |
| **Owl (Father).** …So does defeating the Divine Dragon without the Father's Bell Charm… Sources disagree on whether you can still fight him after the Divine Dragon once you hold the charm. Beating him first is the safe choice. | Disputed. **Check in game** | [PowerPyx][px-1], [Fandom][fd-2], [Fandom][fd-3], [Gamepressure][gp-1], [Gamepressure][gp-9], [GameSaveLab][gsl-1], [Item notes][notes] | The dispute is real. PowerPyx tested it and fought him after the dragon, and Fandom's bell page agrees. Fandom's ending page and Gamepressure say he must be beaten first. |
| **Shura ending.** Siding with Owl on the castle roof ends the run here and gives up… They can be done in a later run. | Confirmed | [PowerPyx][px-6], [Gamepressure][gp-3], [Fandom][fd-6] | Clearer as an instruction, same meaning. |
| **Purification ending.** …Some guides also say Lady Butterfly must be beaten before the charm can be used. | Disputed. **Check in game** | [Fandom][fd-2], [Item notes][notes], [GameSaveLab][gsl-1], [PowerPyx][px-1], [Gamepressure][gp-1] | Fandom and the item notes both require Lady Butterfly, and GameSaveLab says maybe. PowerPyx and Gamepressure don't mention her, which isn't the same as saying she's optional. |
| **Return ending.** …Guides also advise finishing the Divine Child's steps before the Divine Dragon. The exact cutoff is unknown, and some players report finishing later steps afterwards… | Disputed. **Check in game** | [PowerPyx][px-1], [Fandom][fd-4], [Gamepressure][gp-2], [GameWith][gw-1], [GameSaveLab][gsl-1] | PowerPyx, Fandom, Gamepressure and GameSaveLab say to finish before the dragon. **New:** GameWith's steps collect the Frozen Tears right before the last fight, which is after the dragon. Two players in PowerPyx's comments also finished late. |
| **Story choice in This Run.** Owl asks you to side with him on the castle roof. Refusing leads to him, Fountainhead Palace and the Sword Saint… | Confirmed | [PowerPyx][px-1], [Gamepressure][gp-9], [GameWith][gw-5] | Clearer as an instruction, same meaning. |

### Boss notes, names and places

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| Great Serpent: Needs Puppeteer Ninjutsu, kite route from Senpou Temple | Confirmed. **Check in game** | [PowerPyx][px-7], [Fandom][fd-12], [Gamepressure][gp-5], [Samurai Gamers][sg-3] | Tells the player what to do, and stops them chasing the wrong snake. Fandom is the source for the second snake here, and the handbook also cites Fextralife. Gamepressure alone says the serpent isn't there until it has attacked you in Sunken Valley. |
| Great Colored Carp: Feed it Truly Precious Bait from a Pot Noble | Confirmed. **Check in game** | [PowerPyx][px-3], [Fandom][fd-8], [Fandom][fd-13] | The note stops before the step that gives the achievement. PowerPyx is the one source for the achievement appearing on that pickup. Two sources agree on where the body is. |
| Guardian Ape (Mortal Blade): After winning the second fight, finish the ape with the Mortal Blade | Confirmed | [Fandom][fd-14], [Gamepressure][gp-10], [Gamepressure][gp-11], [PowerPyx][px-7] | Says where. Fandom says the body stays there, so it can be done later. |
| Owl (Father): Needs Father's Bell Charm | Confirmed | [PowerPyx][px-1], [Fandom][fd-2], [Gamepressure][gp-1] | Says who has it. |
| Region: Hirata Estate (Owls Memory) | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | It needs an apostrophe, and the current name gives the story away while the warning is still closed. |

### Areas and idols

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| Castle note: When the castle is invaded, most idols here stop working for a while. | Confirmed. **Check in game** | [Gamepressure][gp-4], [Fandom][fd-5], [PowerPyx][px-8], [GameWith][gw-2] | Says which one still works and what to do. Gamepressure and Samurai Gamers say you light them again as you go. GameWith says you have to beat the bosses first. |
| Near Secret Passage (no "opens after" rule) | Not settled. **Check in game** | [Gamepressure][gp-2], [PowerPyx][px-2], [Samurai Gamers][sg-2], [Fandom][fd-16] | Gamepressure calls it a new idol at the end of the game. The other two reach it then, using a key Emma gives you after the dragon. None proves it's closed earlier or on the Shura route, so the app has a note and no rule. |

### Prayer beads

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| **Snake Eyes Shirafuji** · Ashina Depths | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | This is the other Snake Eyes. Shirahagi guards the Poison Pool and Shirafuji is in Sunken Valley. Samurai Gamers mixes the two up as well. |
| **Snake Eyes - Gun Fort** · Sunken Valley | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | This one is below the Sunken Valley idol, before you reach the Gun Fort. |
| **Hidden Wall - Main Hall** · Hirata Estate · Pickup | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Samurai Gamers][sg-4], [Item notes][notes] | It's in a chest, behind a turning wall near the Hirata Audience Chamber idol. Main Hall is an idol at Senpou Temple. |
| **Hidden Wall - Map Room** · Ashina Castle · Pickup | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Samurai Gamers][sg-4], [Item notes][notes] | It's in a chest. No source calls it a map room, and the idol name is what a player can travel to. |
| **Lone Shadow Swordsman - Depths Cave** · Ashina Castle | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Samurai Gamers][sg-4] | His name is Longswordsman, and he's down the well at Ashina Reservoir. "Depths" sounds like Ashina Depths. |
| **Pond Cave - Buddha Statue** · Senpou Temple | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | There's no cave involved. It's underwater beside the sunken statue. |
| **Mibu Village River Chest** · Ashina Depths | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | It's in the pond, not the river, and you can't get it until you can dive. |
| **Red-Eyes Ashina Elite** · Ashina Castle (Night) | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Uses his name. He's in the hidden room by the dojo stairs, after the Divine Dragon. |
| **Seven Ashina Spears - Ashina Reservoir** · Ashina Castle (Night) | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Uses his name, so he isn't confused with the other Seven Spears boss. |
| **Seven Spears Shikibu Toshikatsu** · Ashina Castle | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Full name. He's below the Moon-view Tower. |
| **Samurai general Naomori Kawaradi** · Ashina Outskirts | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Samurai Gamers][sg-4], [Item notes][notes] | Misspelled. The gourd seed list already has it right. |
| **Samurai General Tenzen Yamauchi** · Ashina Outskirts | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Matches the other generals. |
| **Samurai General Kuramosuke Matsumoto** · Ashina Castle | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Misspelled. |
| **Juzuo the Drunkard** (with a space at the end) · Hirata Estate | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Misspelled. The second one is already right. |
| **Tojujiro the Glutton - Hidden Forest** · Ashina Depths | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Misspelled. |
| **Dungeon Entrance Merchent** · Ashina Castle | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | Misspelled. He's right by the Abandoned Dungeon Entrance idol and sells it for 1,400 sen. |
| **Long-Armed Centipede Giraffe** and **Long-Armed Centipede Sen'un** | Wrong | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes] | The enemies are called Long-arm. |
| **O'rin of the Water** · Ashina Depths | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | Capital R. |
| **Lone Shadow Masanaga the Spear Bearer** · Ashina Castle (Dusk) | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [GameWith][gw-2] | Says which Masanaga it is. He's gone after the Divine Dragon. Fandom, GameWith and the item notes say his bead then moves to the Offering Box. PowerPyx says you've missed it. |
| **Lone Shadow Vilehand - Upper Dojo** · Ashina Castle (Dusk) | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | Ashina Dojo is the idol's name. |
| **Chained Ogre Antechamber** · Ashina Castle (Dusk) | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | He's on the ground floor below the Upper Tower - Antechamber idol, not next to it. |
| **Head Priests Temple - Hidden Attic Shrine** · Ashina Depths | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | Needs the apostrophe. You get in from under the house, through a turning floor. |
| **Poison Lake - Buddha Head** · Ashina Depths | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | The area is called Poison Pool. Gamepressure says it's in a chest, but the others don't. |
| **Grave Mounds** · Sunken Valley | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | Gives the idol to start from. You double back from it. |
| **Floor Boards - Cave System** · Sunken Valley | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | You drop through a hole in the floor of the room where you fight Long-arm Centipede Giraffe. |
| **Underwater Chest - Carp Skeleton** · Fountainhead Palace | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Samurai Gamers][sg-4], [Item notes][notes] | It's right. This matches the wording on the materials page. Item notes say two Headless guard it. |
| **Shigekichi of the Red Guard - Drunkard** · Ashina Castle  (Night) | Disputed. **Check in game** | [Fandom][fd-15], [Fandom][fd-9], [Gamepressure][gp-6], [PowerPyx][px-5], [Item notes][notes] | Fandom, the item notes and PowerPyx's walkthrough put him in Ashina Outskirts, across the bridge from Old Grave. Gamepressure and PowerPyx's bead list put him under Ashina Castle. Also fix the double space. The page already hides it, so the region isn't split today. |
| **- Past** on Masanaga and Juzou · Hirata Estate (Owls Memory) | Confirmed | [PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12] | "Owls" needs an apostrophe, and the new name doesn't give the story away. |
| Regions **Ashina Castle (Dusk)** and **(Night)** | Can't be verified. **Check in game** | [PowerPyx][px-5], [Gamepressure][gp-12], [Fandom][fd-15] | No source uses time of day as the name. The invasions are what guides use, and they tell a player when these bosses show up. If you like Dusk and Night, they're harmless. |

### Gourd seeds

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| **Gun Fort Hut** · Sunken Valley | Wrong | [PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13], [GameWith][gw-6], [Item notes][notes] | It's well before the Gun Fort, so the current name sends you too far. |
| **Outskirts Stairway Idol** · Ashina Outskirts | Confirmed. **Check in game** | [PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13], [GameWith][gw-6] | It isn't at the idol. Gamepressure says it's in a chest and the item notes list a pickup, so the type is still open. |
| **Naomori Kawarada Seed Drop** · Ashina Outskirts - Gate Path | Confirmed | [PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13] | The region should match the others so it isn't grouped by itself. GameWith credits this one to Tenzen Yamauchi, and three other sources disagree. |
| **Fujioka the Info Broker** · Temple | Confirmed | [PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13], [GameWith][gw-6] | "Temple" sounds like Senpou Temple. He sells it for 2,000 sen, but only moves there after you meet him in Ashina Castle. |
| **Praying Monks Feet** · Senpou Temple | Confirmed | [PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13], [GameWith][gw-6] | Easier to picture. It's in the hall full of crickets. |
| **Canopy Tree** · Mibu Village | Confirmed | [PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13] | Says which tree. |

### Lapis Lazuli and Treasure Carp Scales

| Text before | Verdict | Sources | Why it changed |
| --- | --- | --- | --- |
| Deep carp and lake-bottom places in Hirata Estate, Ashina Castle, Sunken Valley, Ashina Depths and Fountainhead Palace | Confirmed | [PowerPyx][px-4], [Fandom][fd-17], [GameWith][gw-7], [Gamepressure][gp-14] | A player can waste a lot of time before they learn to dive. Beating the Corrupted Monk in Ashina Depths gives it to you. |
| Buy from the Exiled Memorial Mob | Confirmed | [PowerPyx][px-4], [Fandom][fd-17] | The price helps you plan the trip. |
| Hidden room below Mibu Manor | Confirmed | [PowerPyx][px-4], [Fandom][fd-17], [GameWith][gw-7] | The way in is the hard part. |
| Quest: first / second reward from the Great Carp's attendant | Disputed. **Check in game** | [PowerPyx][px-4], [Fandom][fd-17], [Fandom][fd-7], [Item notes][notes] | Says what to do. The dispute: PowerPyx says these are gone once you poison the carp. Fandom and the item notes say you can still take them from his body. |
| Quest: give the Head Priest Water of the Palace, reload, then kill him | Confirmed | [PowerPyx][px-4], [Fandom][fd-18], [Fandom][fd-17] | Says where the water is. |
| Seven "Lake carp…" places in Fountainhead Palace | One source. **Check in game** | [Item notes][notes] | The total is confirmed by every list. The exact spots come only from the item notes, because the guides show them on video instead of in words. |
| Defeat the Shichimen Warrior | Confirmed | [PowerPyx][px-3], [Fandom][fd-19], [Hold To Reset][hr-2] | There's more than one Shichimen Warrior. |
| Buy from a Pot Noble | Confirmed | [PowerPyx][px-3], [Fandom][fd-19], [Hold To Reset][hr-2], [GameWith][gw-3] | You need to save scales for it. |
| Quest: reward for using a Pot Noble's bait | Confirmed | [PowerPyx][px-3], [Fandom][fd-19], [Fandom][fd-8] | The Lapis is left behind where he sat, and nothing in the game points you back there. |

**What siding with Owl costs** — Two of the eight beads are in the second Hirata Estate, three are in Fountainhead Palace, and three come after the Divine Dragon. That count is ours.

**Where the app differs from the review** — The gourd seed in Mibu Village is listed under Ashina Depths, like the bead there and the idols. Bead regions keep the invasion they belong to, except Shigekichi's. Near Secret Passage never shows as closed. A note says it may not open before the Divine Dragon.

## Tips that are new

| Where | Tip | Sources |
| --- | --- | --- |
| Prayer beads | If a miniboss has left the castle or outskirts, buy the bead from the Offering Box at the Dilapidated Temple for 1,500 or 2,200 sen | [Fandom][fd-1], [Item notes][notes] |
| Fountainhead Palace, on the areas page | Bring Kuro his items, let Emma help with the incense, then pray in the Wedding Cave in Ashina Depths | [Gamepressure][gp-7], [PowerPyx][px-1] |
| Anything underwater | You can't dive until you beat the Corrupted Monk in Ashina Depths | [PowerPyx][px-5], [Gamepressure][gp-12], [Fandom][fd-17] |
| Ninjutsu page | Bloodsmoke comes from Genichiro, Puppeteer from the Folding Screen Monkeys, and Bestowal from finishing the Headless Ape with the Mortal Blade | [PowerPyx][px-7], [Samurai Gamers][sg-5] |
| Mushin Esoteric Text | Learn the last skill in another text. Then talk to Isshin, or to the Tengu at Great Serpent Shrine | [Gamepressure][gp-15], [Fandom][fd-20] |
| Loaded Spear | Its room is blocked once the castle is invaded. The Offering Box may sell it for 2,800 sen after the Divine Dragon | [PowerPyx][px-9], [GameWith][gw-2], [Fandom][fd-21] |

The app adds that guides disagree about Lone Shadow Masanaga's bead moving to the Offering Box, and about the Loaded Spear still being there after the Divine Dragon.

## Left out to keep the app short

These are still true or still open. They were cut on 2027-01-01 because a player can manage without them:

- **Great Serpent:** the other snake, the one guarding a shrine, can't be killed.
- **Listening in on Kuro:** some guides say it works before the Owl fight too.
- **Return ending:** a few players finished late steps after the dragon.
- **Shigekichi:** guides disagree on which area he's in. The app still says where to find him.
- **Pine Resin Ember and Malcontent's Ring:** we found no way to miss them.

## Confirmed without changes

**Story warnings**

- **Immortal Severance ending.** Siding with Owl on the castle roof closes this ending for the run and leads to the Shura ending instead. ([PowerPyx][px-1], [Gamepressure][gp-9], [GameWith][gw-5])
- **You refused Owl,** so Emma and Isshin Ashina are closed until New Game+. ([PowerPyx][px-1], [GameSaveLab][gsl-1], [GameWith][gw-5])
- **You sided with Owl,** so the six loyal bosses are closed until New Game+. ([PowerPyx][px-6], [Gamepressure][gp-3], [Fandom][fd-6])
- **Owl (Father), once the dragon is dead.** Without the charm he is lost for this run. With it, sources disagree. The dispute is covered in the Owl (Father) row above. *Disputed.* ([PowerPyx][px-1], [Fandom][fd-2], [Fandom][fd-3], [Gamepressure][gp-9])

**Boss notes, names and places**

- The other 14 main bosses, their names and regions ([PowerPyx][px-6], [GameWith][gw-4], [Fandom][fd-15], [Gamepressure][gp-11])
- The other 3 hidden boss names and regions ([PowerPyx][px-6], [Gamepressure][gp-11], [Fandom][fd-12])

**Areas and idols**

- The other 54 idol names, in the right areas ([Hold To Reset][hr-4], [Fandom][fd-22])
- Fountainhead Palace opens after Great Shinobi Owl ([PowerPyx][px-1], [Gamepressure][gp-7], [Fandom][fd-13])
- Flames of Hatred opens after the Divine Dragon ([Gamepressure][gp-16], [Fandom][fd-23], [PowerPyx][px-3])

**Prayer beads**

- Attic Chest, Ashina Castle Gate (chest) ([PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Samurai Gamers][sg-4])
- Chained Ogre, Blazing Bull, Shinobi Hunter Enshin of Misen, Ashina Elite Jinsuke Saze, Armored Warrior ([PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes])
- Dual Ape drops 1 and 2 ([PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12])
- Sakura Bull of the Palace and Okami Leader Shizu ([PowerPyx][px-5], [Fandom][fd-15], [Gamepressure][gp-12], [Item notes][notes])

**Gourd seeds**

- Upper Tower Antechamber Chest ([PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13], [GameWith][gw-6])
- Battlefield Memorial Mob Vendor (1,000 sen, up the stairs after Gyoubu) ([PowerPyx][px-8], [Fandom][fd-11], [Gamepressure][gp-13], [GameWith][gw-6])
- Palace Grounds Large Chest ([PowerPyx][px-8], [Fandom][fd-11], [GameWith][gw-6])

**Tools, texts and ninjutsu**

- All 10 prosthetic tool names ([GameWith][gw-8], [Samurai Gamers][sg-6], [PowerPyx][px-9], [Fandom][fd-24])
- All 5 esoteric text names ([Samurai Gamers][sg-7], [Gamepressure][gp-15], [Fandom][fd-20])
- All 3 ninjutsu names ([PowerPyx][px-7], [Samurai Gamers][sg-5])

**Lapis Lazuli and Treasure Carp Scales**

- All the tool upgrades need 10 on one character, but one run has at most 6. ([PowerPyx][px-3], [Fandom][fd-19], [GameWith][gw-3])
- No achievement needs all 42. ([PowerPyx][px-4], [PowerPyx][px-6])
- The other scale places, their areas and all 42 scales ([PowerPyx][px-4], [Fandom][fd-17], [Gamepressure][gp-14], [Item notes][notes])
- Defeat the Demon of Hatred (2) ([PowerPyx][px-3], [Fandom][fd-19], [Gamepressure][gp-16])

**Notes on the pages**

- The idol page's note that nobody knows what Ashina Traveler checks. PowerPyx lists nine areas and Hold To Reset points at idols. *Disputed.* ([PowerPyx][px-6], [Hold To Reset][hr-4])
- The notes about carp pickups, shop purchases in later runs, Koremori's reward, fitted tools, and what each page counts describe how our tracker works. No wiki can check them. Koremori's reward needs a save to settle. *Can't be verified.* ([our code, not a wiki][src-1])

[fd-1]: https://sekiro.fandom.com/wiki/Offering_Box
[fd-2]: https://sekiro.fandom.com/wiki/Father%27s_Bell_Charm
[fd-3]: https://sekiro.fandom.com/wiki/Ending_3:_Purification
[fd-4]: https://sekiro.fandom.com/wiki/Ending_4:_Return
[fd-5]: https://sekiro.fandom.com/wiki/Mortal_Blade
[fd-6]: https://sekiro.fandom.com/wiki/Ending_1:_Shura
[fd-7]: https://sekiro.fandom.com/wiki/Precious_Bait
[fd-8]: https://sekiro.fandom.com/wiki/Truly_Precious_Bait
[fd-9]: https://sekiro.fandom.com/wiki/Shigekichi_of_the_Red_Guard
[fd-10]: https://sekiro.fandom.com/wiki/Divine_Child_of_Rejuvenation
[fd-11]: https://sekiro.fandom.com/wiki/Gourd_Seed
[fd-12]: https://sekiro.fandom.com/wiki/Great_Serpent
[fd-13]: https://sekiro.fandom.com/wiki/Great_Coloured_Carp
[fd-14]: https://sekiro.fandom.com/wiki/Headless_Ape
[fd-15]: https://sekiro.fandom.com/wiki/Prayer_Bead
[fd-16]: https://sekiro.fandom.com/wiki/Secret_Passage_Key
[fd-17]: https://sekiro.fandom.com/wiki/Treasure_Carp_Scale
[fd-18]: https://sekiro.fandom.com/wiki/Head_Priest
[fd-19]: https://sekiro.fandom.com/wiki/Lapis_Lazuli
[fd-20]: https://sekiro.fandom.com/wiki/Mushin_Esoteric_Text
[fd-21]: https://sekiro.fandom.com/wiki/Gyoubu%27s_Broken_Horn
[fd-22]: https://sekiro.fandom.com/wiki/Sculptor%27s_Idol
[fd-23]: https://sekiro.fandom.com/wiki/Demon_of_Hatred
[fd-24]: https://sekiro.fandom.com/wiki/Category:Prosthetic_Tools
[gp-1]: https://www.gamepressure.com/sekiro-shadows-die-twice/purification/z6c1a1
[gp-2]: https://www.gamepressure.com/sekiro-shadows-die-twice/return/z7c1a2
[gp-3]: https://www.gamepressure.com/sekiro-shadows-die-twice/shura/z0c18d
[gp-4]: https://www.gamepressure.com/sekiro-shadows-die-twice/why-cant-i-teleport-to-ashinas-castle/zac115
[gp-5]: https://www.gamepressure.com/sekiro-shadows-die-twice/great-serpent-the-2nd-and-3rd-fight/zbc11f
[gp-6]: https://www.gamepressure.com/sekiro-shadows-die-twice/shigekichi-of-the-red-guard/zfc1b9
[gp-7]: https://www.gamepressure.com/sekiro-shadows-die-twice/how-to-enter-the-fountainhead-palace/z0c17e
[gp-8]: https://www.gamepressure.com/sekiro-shadows-die-twice/immortal-severance/z5c1a0
[gp-9]: https://www.gamepressure.com/sekiro-shadows-die-twice/important-information-about-endings/zfc18c
[gp-10]: https://www.gamepressure.com/sekiro-shadows-die-twice/headless-guardian-ape-in-ashina-depths/zbc0f2
[gp-11]: https://www.gamepressure.com/sekiro-shadows-die-twice/trophy-list/z8c032
[gp-12]: https://www.gamepressure.com/sekiro-shadows-die-twice/prayer-beads/z0c08e
[gp-13]: https://www.gamepressure.com/sekiro-shadows-die-twice/gourd-seeds/z1c08f
[gp-14]: https://www.gamepressure.com/sekiro-shadows-die-twice/treasure-carp-scales/zcc090
[gp-15]: https://www.gamepressure.com/sekiro-shadows-die-twice/esoteric-texts-skill-books/z5c099
[gp-16]: https://www.gamepressure.com/sekiro-shadows-die-twice/demon-of-hatred/z7c1ba
[gsl-1]: https://gamesavelab.com/sekiro-shadows-die-twice/guides/missable-achievements-and-endings/
[gw-1]: https://gamewith.net/sekiro/article/show/8744
[gw-2]: https://gamewith.net/sekiro/article/show/8488
[gw-3]: https://gamewith.net/sekiro/article/show/8633
[gw-4]: https://gamewith.net/sekiro/article/show/8357
[gw-5]: https://gamewith.net/sekiro/article/show/8558
[gw-6]: https://gamewith.net/sekiro/article/show/8518
[gw-7]: https://gamewith.net/sekiro/article/show/8509
[gw-8]: https://gamewith.net/sekiro/article/show/8491
[hr-1]: https://holdtoreset.com/how-to-unlock-all-endings-in-sekiro-shadows-die-twice-guide/
[hr-2]: https://holdtoreset.com/where-to-buy-lapis-lazuli-in-sekiro-shadows-die-twice/
[hr-4]: https://holdtoreset.com/all-sculptors-idols-locations-list-in-sekiro-shadows-die-twice/
[notes]: https://github.com/thefifthmatt/SoulsRandomizers/blob/master/dists/Base/annotations.txt
[px-1]: https://www.powerpyx.com/sekiro-shadows-die-twice-how-to-get-all-endings/
[px-2]: https://www.powerpyx.com/sekiro-shadows-die-twice-fountainhead-palace-walkthrough/
[px-3]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-lapis-lazuli-locations/
[px-4]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-treasure-carp-scale-locations/
[px-5]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-prayer-bead-locations/
[px-6]: https://www.powerpyx.com/sekiro-shadows-die-twice-trophy-guide-roadmap/
[px-7]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-ninjutsu-locations/
[px-8]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-gourd-seed-locations/
[px-9]: https://www.powerpyx.com/sekiro-shadows-die-twice-all-prosthetic-tool-locations/
[sg-1]: https://samurai-gamers.com/sekiro-shadows-die-twice/ashina-castle-shinobi-invasion-walkthrough/
[sg-2]: https://samurai-gamers.com/sekiro-shadows-die-twice/ashina-reservoir-secret-passage-walkthrough/
[sg-3]: https://samurai-gamers.com/sekiro-shadows-die-twice/great-serpent-boss-guide/
[sg-4]: https://samurai-gamers.com/sekiro-shadows-die-twice/prayer-bead-locations-list/
[sg-5]: https://samurai-gamers.com/sekiro-shadows-die-twice/shinobi-ninjutsu-list/
[sg-6]: https://samurai-gamers.com/sekiro-shadows-die-twice/shinobi-prosthetic-tools-list/
[sg-7]: https://samurai-gamers.com/sekiro-shadows-die-twice/where-to-find-esoteric-texts/
[src-1]: https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker

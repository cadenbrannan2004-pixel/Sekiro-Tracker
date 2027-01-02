# Product direction and decisions

## Accepted direction · 2026-12-28

**A companion for play.** A player should be able to find a missing objective, see how to get it, then return to the game. The layout for this was decided on [2026-12-30](#accepted-direction--2026-12-30).

**100% achievement guidance.** Bring tracking, gear acquisition, farming routes, boss videos, and the owner's written tips together. Show help at the point where the player needs it. Preserve the existing read-only relationship with game saves.

**Repository handbook.** Keep project knowledge in versioned Markdown so contributors and new coding chats share the same context. M0 covers development context only.

**No explanatory comments in code.** The owner asked for them to be removed in [PR #14](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/pull/14). Disclaimers, source credit, the save-data warning, runtime help text, and formatter directives stay.

## Accepted direction · 2026-12-29

**Show what Steam doesn't.** The tracker should show which pieces are missing, what can be missed or locked out, ending progress, scarce resources, and how to get each thing. It should not just repeat achievement names and status. Steam holds only one account-wide unlock per achievement, while the save holds the detail for each character.

**Achievements stay listed.** Every achievement should always stay listed and mark itself complete when the player's Steam account has it. It should never disappear, including on a new character or slot.

**Missing pieces come from the save.** Details should follow the selected character. A Steam unlock does not prove that the current run has those items or kills.

**Warnings are light by default.** A warning is one short line that does not name the choice or its outcome. Opening it shows the choice or deadline, and what the player would give up. Uncertain or conflicting claims say so in the opened text. Ending steps and boss names stay visible.

**Finite materials show what is held.** The page keeps 42 Treasure Carp Scales as a reference, and labels the held amount as what the player has now. The same applies to every material whose amount drops when used. A held amount is never shown as a completed or lost milestone.

**Scales and Lapis Lazuli count for the whole account.** In the owner's words: "The item quantities should be account wide progress not a single playthrough's progress." This replaces the earlier choice to lead with what was found this run.

- The main number adds up every character and run the tracker has seen, and never goes down. It says "at least" when some could be missing, and is never guessed upward.
- **Replaced on [2027-01-01](#accepted-direction--2027-01-01).** Places stay found once any character has found them. Places from runs finished before the tracker was installed can't be known, so they show as "No record yet", never as missed. "Hide collected items" hides the places already found.
- The held amount stays, for the selected character. This run's count [heads the place list](#accepted-direction--2027-01-01). A story cut-off applies only to that run and never lowers account progress.
- All the tool upgrades need 10 Lapis Lazuli on one character. The page says so, and shows how many of the 10 the selected character has collected.
- The page never suggests that all 42 scales are needed, and says so where the total could be wrong.

The bosses and idols in This Run stay per run, as the owner asked.

**Bosses are read automatically.** No boss is ticked by hand. The three without an achievement count as beaten when any character in the save has beaten them. If the save can't show it, the boss is unknown.

**The current run has its own boss list.** It follows the selected character and stays separate from the account-wide achievement bosses. Players said they like seeing current run progress. It shows what is beaten, up next, optional, and cut off, and starts over in New Game+. A boss is shown as cut off only when the save proves it. Uncertain cases say so.

**The current run also shows areas and idols.** They sit with the run's bosses in one This Run section, with one closed line per area. The save shows idols found, not places visited, so an area without one says "No idols found yet", never "not reached" or "missed". An idol says it opens after a boss only when published sources support that, and an area or idol is cut off only when the save proves it. This is not shown as progress for Ashina Traveler, because its trigger is unknown.

**A compact view for small windows.** Approved by the owner on 2027-01-01. It is off by default. It tightens the space around rows and cards and keeps the text the same size. Rows and buttons stay at least 24 pixels tall.

**Hidden achievements keep their names.** Showing their names with the short descriptions is fine as it is.

## Accepted direction · 2026-12-30

**A dashboard with a sidebar.** In the owner's words: "Redesign the UI to have a more dash board look with a side tab that can be collapsable if the player does not want to see it. I want everything to basically be separated in their own categories but still have the necessary guides. The main front page though should be the current playthroughs stats that we have already implemented." This reverses the 2026-12-28 choice to avoid dashboards and separate tabs for each collectible.

- Each category has its own page, and one shows at a time. Its videos, warnings, notes, and places stay beside the item they help with.
- This Run is the home page. It keeps the run, the selected character, and the whole account in separate, labeled groups.
- The sidebar hides fully. One small button always brings it back, and the choice is remembered. In a narrow window it opens over the page instead of squeezing it.
- The character picker, save status, update prompt, and error notice are on every page, including pages that cover the whole account.
- Turning off a section hides its page and its sidebar entry. Settings is always there.
- The original colors, both themes, and the icons stay. Ninjutsu has its own icon, because This Run uses the flame.

**The player can reorder the sidebar, and nothing else is customized.** The owner chose this on 2027-01-01.

- The list in Settings that hides pages also moves them up or down. Settings stays last, and This Run stays the home page wherever it sits.
- A page added in a later version goes after the page it normally follows. Names the app doesn't know are ignored.
- The owner turned down background images and GIFs, accent colors, moving cards, and character pictures. Don't build them or leave room for them.

**A Skills page with one closed line per tree.** The owner chose this on 2027-01-01 over a page that lists every skill at once.

- It shows the 42 skills that Height of Technique needs, for the selected character. It has its own place in the sidebar and can be turned off.
- It says how many unspent points the character has and how many more the rest need. That number never goes below 0.
- If the skills can't be read, the page says so and never shows 0 of 42.
- It must not be released until the owner has run the [check on their own save](research.md#check-your-skills).

**Hide spoilers is a setting, off by default.** Approved by the owner on 2027-01-01. It covers the names and tips of bosses, areas and endings the selected character hasn't reached. A click shows one until the tracker closes.

- An area is reached when one of its idols is lit, or a bead, seed or boss there is done.
- A boss is reached when this character has beaten it, when Steam or another character in the save has it, or when it is up next in an area already reached.
- An ending is reached when Steam has it or all its steps are ticked.
- In New Game+ every boss and area is reached. Endings keep their own rule.
- Anything that can't be read stays hidden.
- A tip, skill, text or route is covered when it names something not reached. Prosthetic tool names always show. Totals never change.
- Showing a boss doesn't show its area. The area has its own cover, and search only matches text the player can see.
- Showing an ending also shows its steps, because they are the point of opening it. Its help text says "Click to show it. Its steps name bosses and areas." Those names stay covered everywhere else.
- A covered warning about missing something says "Hidden warning", looks like the other warnings, and has the help text "You could miss something. Click to show it." Other tips say "Hidden tip".
- Search leaves hidden things out. The new item message only names bosses that were just beaten.

**Light is the default theme.** In the owner's words: "the light mode should be the default mode when on first download and load up of the application." The app starts in light whatever the system uses, and Reset all settings goes back to light. A saved choice always wins. This replaces following the system theme.

**No petals.** The owner asked for the falling petals to be removed completely. A settings file that still mentions them keeps working.

**The tracker can open on the last page.** Approved by the owner on 2027-01-01. It opens on This Run unless the player picks the last page they used. Settings never counts as the last page. If the last page has been turned off since, the first page that is still on opens.

**The next release is v2.0.0.** In the owner's words: "Also the 1.0 needs to change to a 2.0 since this is a complete appplication redo." It was going to be v1.1.0, which was never tagged or published. v1.0.0 stays as the name of the release published on 2026-11-12.

**Work is tested together on `dev` before it reaches `main`.** The owner approved a test branch. Every branch starts from `dev` and its PR goes there. The combined build is tested on Windows, then one PR brings it to `main`, where the release is tagged. From v2.0.0 on, this keeps `main` at what has been released. It also shows problems that appear only when changes meet. [The steps are in the release guide](releasing.md#branches).

**Ending ticks stay in New Game+.** The ending steps a player has ticked stay as they are when the character starts New Game+. Nothing resets, and there is no separate checklist for each run.

**Names and ending ticks belong to one character.** They are kept per Steam account and slot. When a slot looks reused, the tracker asks the player once and never decides by itself, because [no save field identifies a character](character-identity.md). Nothing is deleted after "new", so a wrong answer can be undone in Settings. The endings checklist used to be shared, so the old ticks were copied to every character. We can't know whose they were.

**An old version says so, and never forces an update.** In the owner's words: "when any new additions or features could be made then that button will appear so that user will be able to Download the latest features. This also means that the applications needs a warning to players that it is an old version with an update button." A message on every page gives both versions, with Update now, What's new, and Later. Later hides it until the next launch, or until a newer version comes out. The sidebar shows the version and a button to check by hand.

**Outside contributors are welcome.** In the owner's words: "I do plan on advocating for people to help make this application better." [CONTRIBUTING.md](../../CONTRIBUTING.md) is written for a player or developer arriving for the first time. Steps only the owner uses are in [releasing](releasing.md).

**Tips say what to do and where.** The owner approved new wording for every tip after [a check against several guides](tips.md). When guides disagree, the app gives the safe advice and says so. When only one guide says something, the app doesn't sound certain. Areas are named after the invasion or visit they belong to, without saying what happens there.

**No screenshots in the app.** Guides are the timestamped videos in the app. Taking new screenshots would take too long, and other people's are not copied. The game's item icons were [allowed later](#accepted-direction--2026-12-31), and nothing else changed. The owner approved these instead:

- Videos also cover the idols that are easy to miss, ending steps, the story choice, and some bosses and materials. Not every item needs one.
- "See pictures" opens a wiki page in the player's browser, and says so. It sits in the opened video's bar. It moves to the row only when there is no video, or when videos are set to open on YouTube.
- A hidden boss card shows only what it needs. How to get it stays closed until the player opens it.
- A row has at most one play button.
- Links that would give away a later boss or the story choice stay inside the warning until the player opens it. Idol links show only in an opened area, on idols that are not found yet and still reachable.
- [Every link, how it was confirmed, and how to change it](guide-links.md).

## Accepted direction · 2026-12-31

**A Farming page.** In the owner's words: "integrate a new tab in the tracker for material farming route guides, videos for all levels of the game(early, mid, and late game) with specific farming routes for specific materials that are needed for any upgrades needed in the 100% and also the same for xp farming in all levels of the game(early, mid and late) with their possible drops from the routes themselves with pngs showing the material images next to all of these routes."

- It covers what 100% needs: the materials and sen for all 30 tool upgrades, and 125 skill points. Attack power and optional skills are left out.
- Early game ends when Genichiro is beaten. Mid game ends when Fountainhead Palace opens. Both change what enemies drop or where the player can go.
- When a material can't sensibly be farmed at a stage, one short line says so and why. No route was made up to fill a gap.
- Lapis Lazuli and the three one-off materials can't be farmed. [Since 2027-01-01](#accepted-direction--2027-01-01) they link straight to where they are found.
- When only one source says something, the text says so or doesn't sound certain. [Every route's sources](farming.md) are recorded.
- It doesn't read the save. Tracking materials would be a separate decision.
- The player picks what they need and gets all its routes, each labeled with its stage. They go early, mid, late, with [the best first inside a stage](farming.md#routes). Skill XP is picked first.
- The owner had the "Where are you in the game?" row removed on the same day. Later places are no longer hidden: the route menu names them once it's opened.
- An item opens on its earliest route, so a new player doesn't land on late-game details. A chosen route is remembered only while the app is open.
- The late-game story warning is one closed line, shown only with a late route.
- General tips for more drops sit behind one closed line below the route.

**The video leads each farming route.** In the owner's words: "The videos need to be more front and center while the written guides are show to be more of a short explanation or the route itself and not listed instructions. A player can piece that together themselves."

- The video fills the column at the top of the route. One short paragraph describes the route, with no numbered steps.
- The video carries the detail, so each one should show the whole run. [The weaker ones are listed](farming.md#videos).
- The starting idol, what's needed first, the numbers, and the possible drops are below it. Enemies are left out, because the video shows them.
- Only one route shows at a time, so players never face a stack of large videos. When there are more, one menu above the video lists them by stage and place. It's a menu because skill XP has 10 routes, and a button for each would push the video out of view.
- Nothing plays until the player clicks. If videos are set to open on YouTube, a large button takes the video's place.

**The game's own item icons, and nothing made by AI.** In the owner's words: "just use the games images already. This doesn't make money or has any ads so I am not worried out that. Absolutely do not use any as generated images."

- This covers in-game item icons only. Screenshots and wiki text are still not copied.
- The icons belong to FromSoftware and its publisher, and the MIT license doesn't cover them. [Every file's source](credits.md#item-icons) is listed.
- Skill XP has no item icon, so it shows as text.

## Accepted direction · 2027-01-01

**The place list for scales and Lapis Lazuli covers this run only.** In the owner's words: "I would like a visual change for both the treasure carps and the lapis. I feel it is way too cluttered with text and the "found before" sections to not track properly since I have found multiple of each material but the markers only show 1-2 marked."

- The flags were read correctly. They clear in New Game+, and the save doesn't record where earlier items were found. A total for every run sat beside markers that could only show one. This replaces "Places stay found once any character has found them" from 2026-12-29.
- Each material shows its icon, the account total, and what this character holds. Lapis Lazuli also shows progress toward the 10 needed.
- The list says "This run: 3 of 42 found", and its markers always agree with that count. "Found before" and "No record yet" are gone. Earlier places are never guessed.
- In New Game+, one short line says why the list is emptier than the total.
- Places are grouped in one closed line per area with a count. A status shared by a whole area is said once, on that line.
- Other caveats sit behind one closed "Good to know" line per material.
- The account total and its stored record work as before. Nothing is deleted or lowered.

**What can't be farmed links straight to where it is found.** In the owner's words: "in the farming section. the not farmable materials need to be directly linked to where they are found when they re clicked in that section. Useless to have a page that tells it it can be found somewhere else when we can just send the user there in the first place."

- The four links open Materials & Texts at that item, with its places open. Back returns to the same farming item.
- The three one-off materials have their own group there. It is a guide only, so it never says if they are found.
- If Materials & Texts is turned off in Settings, the link still opens it. The sidebar entry stays hidden.
- With no characters in the save, the places still show, without markers.

**An ending Steam has is fully checked off and locked.** In the owner's words: "if the achievement fires off, then the ending that was fired that is tied to the actual checklist should be checked off completely, and it shouldn't allow the user to unclick the checklist. [...] that 100% means that the ending has been completed for the whole entire at least that account"

- It shows as complete for every character on that Steam account, whatever they had ticked. This goes beyond [ending ticks belonging to one character](#accepted-direction--2026-12-30), but only for endings Steam has.
- If Steam says no, or can't be read, the checklist stays manual. Unknown never locks anything.
- The lock is worked out on every read and never saved. The player's own ticks stay as they were underneath.

**Search is one small icon on This Run.** The owner isn't a fan of search, but accepts that it helps some people. They chose an icon beside the title over a box that always shows, and called it perfect.

- The icon opens a small box. Results show only while typing, with no filters and no help text. Esc closes it.
- It finds beads, gourd seeds, idols, and bosses by name or area. A result opens the item on its page, even when collected items are hidden.
- It says if an item is found, and nothing about the story choice or what is cut off. Pages turned off in Settings aren't searched.

**Item icons have no background.** The owner compared the grey tile, no background, and a parchment tile, and picked no background. In the owner's words: "A is fantastic go with that"

- Each icon sits straight on the page, with a faint dark shadow in the light theme and a pale glow in the dark one, so dark items stay visible. Skill XP is plain text in the heading color.
- This covers every item icon on the Farming and Materials & Texts pages. It is done in CSS, and the image files are unchanged.
- Lapis Lazuli's own glow ended in a straight edge, so the page fades it out.

**The next round of improvements is approved.** Each part is its own PR, so the owner can take some for v2.0.0 and leave others.

| Part | What was approved |
| --- | --- |
| Window | A "Keep on top" setting, off at first. The window remembers its size and position. |
| This Run numbers | Play time, sen, and unspent skill points for the selected character, in one small row. A number that can't be read is never shown as 0. |
| Search | One box that finds beads, gourd seeds, idols, and bosses, and opens the item. It reveals no more than the pages do. |
| Faster save reading | The same results with less work, if the code stays easy to follow. |
| Skill tracker | Research only. The page was approved later. |

**Back up and restore in one file.** Approved by the owner on 2027-01-01.

- The file has names, ending ticks, account totals and settings. It leaves out the game save, the save location and the window's place, because those belong to one PC.
- The page says that the file can include Steam account IDs and should be kept private.
- The tracker checks the whole file before it changes anything. It refuses a damaged file or one from a newer version.
- It asks "Replace your names, ticks and settings?" before a restore. Steam accounts that aren't in the file are left alone. The higher account total wins.
- It copies the current data first, in its own folder. If it can't, it doesn't restore. If a restore fails partway, it puts the old data back, at the next start if it has to. A damaged copy is kept but never used, and the tracker says so once.
- Only the first open copy of the app can back up, restore or undo.
- If a slot has another character than the backup, it asks the usual Same or New question. On a new PC it asks about every character.
- **Undo restore** brings the old data back once. Anything changed since the restore is lost, except the save location and the window's place.

**Every PR is short and shows its change.** In the owner's words: "there always needs to be screenshots and/or tables to show the changes. Also PRs should be short and concise with no jargen."

- Before and after screenshots when something looks different, a table when it doesn't, or both. Screenshots use made-up save data and show no Steam ID.
- What changes for players comes first. Code names, test internals, and long explanations stay out. What wasn't tested is still said.
- The rule is in [AGENTS.md](../../AGENTS.md), [CONTRIBUTING.md](../../CONTRIBUTING.md#what-your-pull-request-needs), and the PR template.

**Say what was just saved.** Approved by the owner on 2027-01-01.

- A short message appears for a few seconds when the selected character gets something new, such as "Prayer Bead found, 12 of 40. And 3 more." It is on by default.
- It takes the place of the save status in the header, so it never covers a control or moves the page. A screen reader reads only the newest find.
- It covers Prayer Beads, Gourd Seeds, Prosthetic Tools, Esoteric Texts, Ninjutsu and bosses beaten this run. Idols and materials are left out because they change too often.
- It says nothing on the first read, after switching characters or saves, when New Game+ begins, or after a failed refresh or a missing save. It never announces the same thing twice for a character while the app is open.
- A soft sound can play at the same moment. It is off by default, and the page makes the tone itself, so there is no sound file or license.

**Say when the save is missing or can't be read.** Approved by the owner.

- "No save found" and "still reading it" are separate messages. The first has a button to choose the save.
- If the save stops being readable, a warning says progress may be out of date, and the last good progress stays on the page. It clears on the next good read.
- It appears only after three failed reads in a row, because the game may be in the middle of saving.
- If the save is gone, old progress stays only when that exact save was the last one read since the tracker started. If the save was found automatically, it must also belong to the active Steam account, when that is known. Names, answers, and ending ticks can't be changed until the save is found. A name the player already typed is kept and saved then.
- The warning never shows the save's location or the Steam ID. Settings shows the location only after the player opens **Show where it is**.

**The player picks the save file instead of typing its location.** The owner asked for this on 2027-01-01.

- **Choose save file** opens the computer's file picker in the Sekiro save folder, or in the home folder if that doesn't exist. Picking a file uses it at once.
- The tracker checks that the file is a readable Sekiro save first. If it isn't, the page says so and keeps the current save. Canceling changes nothing.
- **Find it automatically** goes back to the save the tracker finds.
- The button in the missing save message opens the same picker.
- A normal browser can't open the picker, so without an app window Settings keeps a text box.

**Settings the owner approved on 2027-01-01**, in this order. Each one is its own small PR. Items 1 to 7 are in `dev`.

1. Text size: small, normal, large, or extra large. It scales the whole page.
2. A short message when something new is saved.
3. A soft sound for the same moment, off by default.
4. Hide spoilers, off by default. Search must respect it.
5. Open on This Run or on the last page.
6. A compact view with tighter rows.
7. Back up and restore the player's own data. It never touches the game save.
8. Window transparency. The owner declined it later the same day, so it won't be built.

Matching the PC's light or dark theme is not approved. The owner later approved [reordering the sidebar](#accepted-direction--2026-12-30) and turned down custom pictures.

**Keep the app's text short.** In the owner's words: "use /pstack:unslop any and all useless or long explanations throughout the whole entire applications. This should only effect the in app wording and descriptions. Remove any long chunky areas and make sure there is no jargon appearing as well in these explanations/descriptions."

- Leave out text that repeats what the page shows. Keep the rest to one short sentence, or two at most, in words a player knows.
- Always keep what can be missed and when, where guides disagree, and the steps to fix a failed update.
- The owner checks tip wording before it goes to `dev`.

**Only the owner merges to `main`.**

## Proposed design test

Imagine a player missing one gourd seed. Can they find the location, read directions from the nearest idol, open a timestamped video if needed, and see the pickup reflected after the next save? Use this scenario to compare mockups before committing to a layout.

## Owner choices still open

- Should optional completionist goals be tracked separately from Steam achievements? Answered only for Treasure Carp Scales, which stay as a held count.
- Would the owner prefer authoring guides in Markdown or a structured editor?
- Should roadmap cards stay here or also appear in GitHub Projects?

The frontend framework, storage migration, platform expansion, and any in-app AI features remain undecided.

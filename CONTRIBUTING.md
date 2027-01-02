# Want to help make Sekiro Tracker better?

Welcome, and thank you for being here! I built this as a personal project, but there's a lot of Sekiro and only one of me. Whether you've beaten it ten times or write Python every day, there's something here for you.

## You don't need to code

- **Try it with your own save.** Play, compare the tracker with your game, and tell me what doesn't match. This is the biggest help right now!
- **Test a setup I don't have,** like another game version, a second Steam account, or New Game+.
- **Correct a tip or a location.** If a guide sends you to the wrong place, I want to know.
- **Suggest a feature** that would have helped you in your own run.

All of these start with [a new issue](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/issues/new/choose).

## Report a problem

Tell me:

- your tracker version (at the bottom of the sidebar), game version, and Windows version
- which page you were on
- what the game shows, and what the tracker shows
- what you did just before, if you remember

**Issues are public, so please never upload your save file, your Steam ID, or a screenshot you haven't checked.** Your save has your Steam ID inside it, and the save location on the Settings page shows it too if you open it. Crop or cover anything private first.

## Change the code

For a small fix, go ahead! For anything big, [open an issue](https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker/issues/new/choose) first so we can agree on it and nobody wastes work.

Everything new goes to the `dev` branch first, so start there:

1. Fork the repository on GitHub.
2. Clone your fork and make a branch from the latest `dev`:

   ```sh
   git clone https://github.com/YOUR-NAME/Sekiro-Tracker.git
   cd Sekiro-Tracker
   git remote add upstream https://github.com/cadenbrannan2004-pixel/Sekiro-Tracker.git
   git fetch upstream
   git switch --no-track -c my-fix upstream/dev
   ```

3. Make your change, [run the checks](#set-it-up-and-run-the-checks), commit it, and push it with `git push -u origin my-fix`.
4. Open a pull request to `dev`. **GitHub will suggest `main`, so change the base branch to `dev`.**

## Set it up and run the checks

You need [Python 3.12](https://www.python.org/downloads/) and [Node.js 22](https://nodejs.org/). On Windows, tick "Add python.exe to PATH" in the Python installer. In the project folder, run:

```sh
python -m pip install uv==0.14.0
uv sync --locked
uv run --locked python -m tools.check
```

The last command is the full check, the same one GitHub runs. The first time needs internet. While you're working, `uv run --locked pytest` runs just the tests, and this tidies the formatting:

```sh
uv run --locked ruff format tests tools/check.py tools/check_version.py tools/compare_saves.py
```

**You don't need Windows, Steam, or the game for the checks.** The tests use made-up saves. You can also open the dashboard in your browser without a save, which is handy for design changes:

```sh
uv run --locked flask --app sekiro_tracker.server run --port 5050
```

Then go to `http://127.0.0.1:5050`. It will be mostly empty, because nothing is reading a save. To see real progress you need Windows and the game. Start the full app there with `uv run --locked python SekiroApp.py`.

## Where things live

| I want to fix… | Look in |
| --- | --- |
| A prayer bead or gourd seed: its name, area, or video | `sekiro_tracker/bead_map.py`, `gourd_map.py` |
| A boss note or video | `sekiro_tracker/boss_map.py` |
| A warning about something you can miss | `sekiro_tracker/route_warnings.py` |
| An ending's steps | `sekiro_tracker/endings.py` |
| Where the lapis and carp scales are | `sekiro_tracker/material_map.py` |
| A farming route or its drops | `sekiro_tracker/farming_map.py`, and its video in `web/links.js` |
| An idol or its area | `sekiro_tracker/idol_map.py` |
| How the save is read | `sekiro_tracker/save_reader.py`, `inventory_reader.py`, `event_flags.py` |
| How the dashboard looks and works | `web/` |
| The tests | `tests/` |

Want to know how it all fits together? Read the [architecture page](docs/handbook/architecture.md). The rest of the [handbook](docs/handbook/README.md) is the project's working notes, so you don't have to read it to help.

## What your pull request needs

- One thing at a time
- A short description in everyday words, starting with what changes for players. No need for code names or long explanations!
- Something that shows the change: before and after screenshots if it looks different, or a small table if it doesn't. Use made-up save data, and check that no Steam ID is showing
- A test if you changed how something works
- For game facts, how you know: you saw it in your own game, or a link to a source
- What you tested, and what you couldn't

**What happens next:** automatic checks run and build a test version of the app. GitHub may wait for me to start them if it's your first time here. Then your change gets a review, and I might ask for some changes. Once it's merged, I test it on Windows together with everything else in `dev`. When that build is ready, it goes out as a new release, and players on v2.0.0 or later get it through the app's own update button! v1.0.0 doesn't have the button, so those players download the new version themselves.

## The firm rules

- **Saves are read-only.** The tracker never writes to a player's save.
- **No personal data.** No saves, Steam IDs, or files the tracker made for you, in code, tests, or screenshots.
- **No copied screenshots or wiki text.** Use your own words and link to the source. The only game pictures in the app are Sekiro's own item icons.
- **No AI-made pictures.** That means anything drawn or generated by AI.
- **No co-author lines or AI credit.** Please leave co-author lines out of your commits, and don't credit AI tools in commits or pull requests. Some tools add those lines by themselves, so check before you push.

The project uses the [MIT license](LICENSE), and your contribution will be shared under it too.

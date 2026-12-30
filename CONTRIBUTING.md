# Contributing to Sekiro Tracker

Read the [handbook](docs/handbook/README.md) and [current handoff](docs/handbook/current.md) first. Check the approved scope before starting a roadmap item.

## Run the pull request checks

Install Python 3.12 and Node.js 22 on your PATH. From the repository root, use the same uv version and commands as [CI](.github/workflows/checks.yml). Skip the first command if uv 0.14.0 is already available. If your Python installation is externally managed, replace the first command with `pipx install uv==0.14.0`.

```sh
python -m pip install uv==0.14.0
uv sync --locked
uv run --locked python -m tools.check
```

The first run needs network access for dependencies and Pyright. No desktop session, Steam account, game, or save is required. On Windows, launch the desktop app separately with `uv run --locked python SekiroApp.py`. Keep saves read-only. Never commit personal saves, Steam identifiers, or generated state.

## Make a change

- Work on a focused branch [from `dev`](#branches). Add synthetic tests under `tests/` and redirect filesystem writes to pytest's temporary directory. Use `uv run --locked pytest` for a quick test run. The full check also runs Node syntax validation and the polling check. The Windows workflow adds two checks of its own: that the app window can save a change, and that a small stand-in exe can update itself.
- Use `uv run --locked ruff format tests tools/check.py tools/check_version.py tools/compare_saves.py`. Ruff lint and Pyright start with the new code and selected parser modules listed in [pyproject.toml](pyproject.toml). Expand coverage as modules are cleaned up. Avoid unrelated formatting changes.
- Use `uv add --dev` for development dependencies and commit the updated lockfile. Update affected handbook pages. In the PR, describe player impact, tests run, and remaining Windows or Steam checks.

## Branches

`main` is the release branch. `dev` holds the work for the next release, so it can be tested together first.

1. Start each feature, fix, chore, or docs branch from the latest `origin/dev`, and open its PR to `dev`.
2. When the work is ready to release, open one PR from `dev` to `main`. While it is open, each merge into `dev` builds the combined exe again. Test that build on Windows.
3. Merge it into `main` with a merge commit, never a squash. The release tag goes on `main`.

An urgent fix can start from `main` and open its PR to `main`. Merge `main` back into `dev` afterwards, so the fix isn't lost. Never delete `dev`.

`main` accepts changes only through a PR with the `checks` and `build` checks passing. Direct pushes, force-pushes, and deletion are blocked, for admins too.

## Versioning

Use `MAJOR.MINOR.PATCH` for breaking changes, compatible features, and fixes respectively. Reserve `vMAJOR.MINOR.PATCH` tags for approved releases. Development changes need no version bump. The version lives in `pyproject.toml`, `uv.lock`, and `VERSION` in `sekiro_tracker/updater.py`. The full check fails when they differ.

## Windows builds and releases

[The Windows workflow](.github/workflows/windows.yml) tests, builds, and smoke-tests `SekiroTracker.exe` on every pull request. Download the build from the `SekiroTracker-windows` artifact on the workflow run within 7 days.

To build on Windows, run the workflow's PyInstaller command from the repository root. Then close any running tracker and run `powershell -ExecutionPolicy Bypass -File tools\smoke_test.ps1`. It uses temporary app data and saves a screenshot of the main screen to `dist\smoke-test.png`. Do not share that image if anything private is on screen.

**The tag workflow has not been run yet.** No version tag has been pushed since it was added, so the draft release step is untested. Check its result closely the first time.

To release, with the owner's approval:

1. If the version changes, update `pyproject.toml` and `VERSION`, then run `uv lock`. Merge the change into `dev`.
2. Open the PR from `dev` to `main`, download its exe, and test it on Windows with the game. Then merge it with a merge commit.
3. Tag that merge commit on main as `vMAJOR.MINOR.PATCH` and push the tag. The workflow stops if the tag and versions differ. Otherwise it builds the app and creates a draft release with the exe attached. It never publishes.
4. Download the exe from the draft and check it on Windows once more, because that is the file players get.
5. Edit the generated notes and remove any AI credit. Check which PRs they cover and correct the range by hand. GitHub may pick a different start, because main's history was rewritten after v1.0.0 and the tag workflow has never run. The owner then publishes the draft by hand as the latest release, not a pre-release. The in-app updater offers it only after that.

The updater asks GitHub for the latest published release, so it never sees a draft or a pre-release. v1.0.0 has no updater at all. Its players must download v2.0.0 by hand, and v2.0.0 is the first version that can update itself.

### Try the update button before publishing

This serves the draft exe from your own PC. The steps have not been run on Windows yet. Never commit or share the changed build.

1. Close the tracker and copy `%APPDATA%\SekiroTracker` somewhere safe.
2. Make an empty folder with a `v2.0.0` folder inside, named after the tag, and put the draft's `SekiroTracker.exe` in the inner one. Add a `latest.json` to the outer one, with the tag being released and the hash from `Get-FileHash v2.0.0\SekiroTracker.exe`, in lowercase:

   ```json
   {"tag_name": "v2.0.0", "assets": [{"name": "SekiroTracker.exe", "browser_download_url": "http://127.0.0.1:8000/v2.0.0/SekiroTracker.exe", "digest": "sha256:HASH"}]}
   ```

3. In the outer folder, run `python -m http.server 8000 --bind 127.0.0.1` and leave it running.
4. In a separate throwaway clone, change `VERSION` in `sekiro_tracker/updater.py` to a lower number such as `1.9.9`, `LATEST_RELEASE` to `http://127.0.0.1:8000/latest.json`, and `DOWNLOADS` to `http://127.0.0.1:8000/`. Build it with the workflow's PyInstaller command.
5. Run that build. A message at the top should say it's an old version. Check that **Later** hides it until the next launch and **Check for updates** in the sidebar brings it back. **What's new** should open your browser, on a page GitHub can't find until the release is published. Then choose **Update now**. It should download the draft, restart as the new version, and keep the settings, names, and checklists. A few seconds later only `SekiroTracker.exe` and an empty `SekiroTracker.exe.lock` should be left beside each other.
6. Stop the server and delete the clone.

The exe is unsigned, so Windows may warn before running it.

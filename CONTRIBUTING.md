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

- Work on a focused branch. Add synthetic tests under `tests/` and redirect filesystem writes to pytest's temporary directory. Use `uv run --locked pytest` for a quick test run. The full check also runs the mocked updater script and Node syntax validation for `web/app.js`.
- H01 is a strict expected failure for name loss. When fixing it, remove the marker and keep the preservation assertions. An unexpected pass fails CI.
- Use `uv run --locked ruff format tests tools/check.py`. Ruff lint and Pyright start with the new code and selected parser modules listed in [pyproject.toml](pyproject.toml). Expand coverage as modules are cleaned up. Avoid unrelated formatting changes.
- Use `uv add --dev` for development dependencies and commit the updated lockfile. Update affected handbook pages. In the PR, describe player impact, tests run, and remaining Windows or Steam checks.

## Versioning

Use `MAJOR.MINOR.PATCH` for breaking changes, compatible features, and fixes respectively. Reserve `vMAJOR.MINOR.PATCH` tags for approved releases. Development changes need no version bump. Before a release, reconcile package metadata with the updater's VERSION and verify the tag matches both. [H07](docs/handbook/issues.md) records the existing mismatch.

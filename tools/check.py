"""Run the same checks locally and in CI from the repository root."""

import subprocess
import sys


def main() -> None:
    for command in (
        ["ruff", "check", "."],
        ["ruff", "format", "--check", "tests", "tools/check.py"],
        ["pyright"],
        [sys.executable, "-m", "pytest", "-rx"],
        [sys.executable, "-m", "tools.test_updater"],
        ["node", "--check", "web/app.js"],
    ):
        print("+", *command, flush=True)
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()

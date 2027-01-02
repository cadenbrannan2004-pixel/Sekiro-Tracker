import subprocess
import sys


def main() -> None:
    for command in (
        ["ruff", "check", "."],
        [
            "ruff",
            "format",
            "--check",
            "tests",
            "tools/check.py",
            "tools/check_version.py",
            "tools/compare_saves.py",
        ],
        ["pyright"],
        [sys.executable, "-m", "tools.check_version"],
        [sys.executable, "-m", "pytest", "-rx"],
        ["node", "--check", "web/app.js"],
        ["node", "tools/test_page_order.js"],
        ["node", "tools/test_poll.js"],
        ["node", "tools/test_material_text.js"],
        ["node", "tools/test_pickups.js"],
        ["node", "tools/test_spoilers.js"],
    ):
        print("+", *command, flush=True)
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()

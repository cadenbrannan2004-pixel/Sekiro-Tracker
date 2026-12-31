from pathlib import Path

import pytest

from sekiro_tracker import server
from tools import licenses


def test_every_package_the_app_needs_has_its_license_text() -> None:
    names = licenses.bundled_packages()
    assert {"flask", "werkzeug", "pywebview", "bottle", "proxy-tools"} <= set(names)
    assert not {"pytest", "ruff", "pyright"} & set(names)
    text = licenses.build()
    for name in [*names, "pyinstaller", "Python", "Microsoft WebView2 SDK", "domJSON"]:
        assert f"{'=' * 78}\n{name} " in text
    assert "Apache License" in text and "Bootloader Exception" in text


def test_a_package_without_a_license_stops_the_build(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(licenses, "package_texts", lambda _name: [])
    with pytest.raises(SystemExit, match="No license text"):
        licenses.build()


def test_the_exe_check_finds_what_has_no_license() -> None:
    text = licenses.build()
    files = [
        "web\\app.js",
        "python312.dll",
        "_ssl.pyd",
        "webview\\lib\\x.dll",
        "flask-3.dist-info\\W",
    ]
    assert licenses.missing(files, {"json", "flask", "webview", "sekiro_tracker"}, text) == []
    assert licenses.missing(["odd.dll", "pytest\\x"], {"ruff"}, text) == [
        "module ruff",
        "file odd.dll",
        "file pytest\\x",
    ]


@pytest.mark.parametrize("built", [True, False])
def test_the_licenses_page(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built: bool) -> None:
    monkeypatch.setattr(server, "WEB_DIR", tmp_path)
    if built:
        (tmp_path / "licenses.txt").write_text("every license ©", encoding="utf-8")
    response = server.app.test_client().get("/licenses.txt")
    assert response.mimetype == "text/plain"
    assert ("every license ©" if built else "Sekiro-Save-Editor") in response.get_data(as_text=True)

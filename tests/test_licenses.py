from importlib import metadata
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
    assert "Lucide Icons and Contributors" in text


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


def installed_scripts(package: str) -> dict[str, str]:
    return {
        file.as_posix(): Path(str(file.locate())).read_text("utf-8")
        for file in metadata.files(package) or []
        if file.suffix in licenses.SCRIPTS and ".." not in file.parts
    }


def test_code_inside_other_packages_has_its_own_notice() -> None:
    scripts = {
        name: text
        for package in ("pywebview", "click")
        for name, text in installed_scripts(package).items()
    }
    page = licenses.build()
    assert licenses.nested(scripts, page) == []
    for owner, script in {
        "Kyle Simpson": "webview/js/lib/polyfill.js",
        "Rousan Ali": "webview/js/lib/polyfill.js",
        "Alex Zaslavsky": "webview/js/lib/dom_json.js",
        "Gregory P. Ward": "click/parser.py",
    }.items():
        assert licenses.nested(scripts, page.replace(owner, "")) == [f"{script} ({owner})"]


@pytest.mark.parametrize(
    ("script", "problem"),
    [
        ("/*! (c) 2020 Some Body */", "Some Body"),
        ("# Copyright (C) 2001-2006 by Some Body.  All rights reserved.", "Some Body"),
        ("# Copyright 2013 Rousan Ali", "Rousan Ali"),
        ("/* MIT License: http://example.com */", "names a license but no owner"),
    ],
)
def test_the_exe_check_finds_nested_code_without_a_notice(script: str, problem: str) -> None:
    page = licenses.build()
    assert licenses.nested({"flask/x.py": script}, page) == [f"flask/x.py ({problem})"]


def test_ordinary_scripts_need_no_notice() -> None:
    script = "names = [Item(c) for c in found]\n# Copyright 2010 Pallets"
    assert licenses.nested({"flask/x.py": script}, licenses.build()) == []


def test_a_module_that_cannot_be_read_stops_the_build(tmp_path: Path) -> None:
    (tmp_path / "space").mkdir()
    (tmp_path / "one.py").write_text("1", encoding="utf-8")
    assert licenses.module_scripts(["json", "space", "one"], tmp_path) == {"one.py": "1"}
    with pytest.raises(SystemExit, match="No source to check for two"):
        licenses.module_scripts(["two"], tmp_path)


@pytest.mark.parametrize("built", [True, False])
def test_the_licenses_page(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, built: bool) -> None:
    monkeypatch.setattr(server, "WEB_DIR", tmp_path)
    if built:
        (tmp_path / "licenses.txt").write_text("every license ©", encoding="utf-8")
    response = server.app.test_client().get("/licenses.txt")
    assert response.mimetype == "text/plain"
    assert ("every license ©" if built else "Sekiro-Save-Editor") in response.get_data(as_text=True)

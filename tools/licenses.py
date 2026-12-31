import re
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "web" / "licenses.txt"
BUNDLED = ("flask", "pywebview", "colorama", "packaging")
LICENSE_NAMES = re.compile(r"(licen[cs]e|copying|notice|authors)", re.I)
EXTRA_TEXTS = {
    "proxy-tools": "proxy_tools.txt",
    "domJSON (part of pywebview)": "domJSON.txt",
    "Microsoft WebView2 SDK (part of pywebview)": "WebView2.txt",
    "Software included in Python": "Python components.txt",
}
PYTHON_FILES = re.compile(
    r"(python\d+|vcruntime140(_1)?|ucrtbase|api-ms-win-.+|lib(crypto|ssl)-3|libffi-8)\.dll"
    r"|(_\w+|pyexpat|select|unicodedata)\.pyd|base_library\.zip",
    re.I,
)


def normal(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def bundled_packages() -> list[str]:
    found: set[str] = set()
    waiting = list(BUNDLED)
    while waiting:
        name = normal(waiting.pop())
        if name in found:
            continue
        try:
            requires = metadata.requires(name) or []
        except metadata.PackageNotFoundError:
            continue
        found.add(name)
        waiting += [
            re.split(r"[^\w.-]", need, maxsplit=1)[0]
            for need in requires
            if not re.search(r"extra ==|darwin", need, re.I)
        ]
    return sorted(found)


def package_texts(name: str) -> list[str]:
    files = metadata.files(name) or []
    return [
        Path(str(file.locate())).read_text("utf-8").strip()
        for file in files
        if ".dist-info" in file.parts[0] and LICENSE_NAMES.match(file.name)
    ]


def python_text() -> str:
    places = (Path(sys.base_prefix) / "LICENSE.txt", Path(metadata.__file__).parents[2] / "LICENSE.txt")
    return next(place for place in places if place.exists()).read_text("utf-8").strip()


def section(name: str, *texts: str) -> str:
    if not any(texts):
        raise SystemExit(f"No license text found for {name}")
    return "\n\n".join([f"{'=' * 78}\n{name}\n{'=' * 78}", *texts])


def build() -> str:
    parts = [
        section("Sekiro Tracker", (ROOT / "LICENSE").read_text("utf-8").strip()),
        (ROOT / "THIRD_PARTY_NOTICES.txt").read_text("utf-8").strip(),
        section(f"Python {sys.version.split()[0]}", python_text()),
    ]
    for name in [*bundled_packages(), "pyinstaller"]:
        texts = package_texts(name)
        if name in EXTRA_TEXTS:
            texts.append((ROOT / "licenses" / EXTRA_TEXTS[name]).read_text("utf-8").strip())
        parts.append(section(f"{name} {metadata.version(name)}", *texts))
    for name, file in EXTRA_TEXTS.items():
        if name != "proxy-tools":
            parts.append(section(name, (ROOT / "licenses" / file).read_text("utf-8").strip()))
    return "\n\n\n".join(parts) + "\n"


def missing(names: list[str], modules: set[str], text: str) -> list[str]:
    covered = set(re.findall(r"^={78}\n(\S+) \S+\n={78}$", text, re.M))
    owners = metadata.packages_distributions()
    problems = []
    for module in sorted(modules - set(sys.stdlib_module_names) - {"sekiro_tracker"}):
        packages = {normal(owner) for owner in owners.get(module, [])}
        if not packages & covered:
            problems.append(f"module {module}")
    for name in names:
        top, _, rest = name.replace("\\", "/").partition("/")
        if top == "web" or (not rest and PYTHON_FILES.fullmatch(top)):
            continue
        folder = re.sub(r"-[^-]+\.dist-info$", "", top).split(".")[0]
        packages = {normal(folder)} | {normal(owner) for owner in owners.get(folder, [])}
        if not packages & covered:
            problems.append(f"file {name}")
    return problems


def check(exe: str) -> None:
    from PyInstaller.archive.readers import CArchiveReader

    archive = CArchiveReader(exe)
    names = [name for name, entry in archive.toc.items() if entry[-1] == "b"]
    page = next(name for name in archive.toc if name.replace("\\", "/") == "web/licenses.txt")
    text = archive.extract(page).decode("utf-8").replace("\r\n", "\n")
    modules = {name.split(".")[0] for name in archive.open_embedded_archive("PYZ.pyz").toc}
    problems = missing(names, modules, text)
    if problems:
        raise SystemExit("No license in the app for: " + ", ".join(problems))
    print(f"licenses ok: {len(names)} files and {len(modules)} modules covered")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        check(sys.argv[1])
    else:
        OUTPUT.write_text(build(), encoding="utf-8", newline="\n")
        print(f"wrote {OUTPUT.name}: {OUTPUT.stat().st_size} bytes")

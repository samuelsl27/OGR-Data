# SPDX-License-Identifier: AGPL-3.0-or-later
"""Freeze OGR Data with PyInstaller, check the executable and pack it (spec 043).

    python packaging/build.py                    # freeze, self-test and pack, for this system
    python packaging/build.py --check-tag v0.1.0 # the tag names the package's version (RF-2)

One folder per program (PyInstaller's ``onedir``, plan 043): Qt and PySide6
stay as replaceable shared libraries (LGPL-3). The check runs the executable
from a temporary folder outside the source tree, without PYTHONPATH or
PYTHONHOME, so it cannot fall back on the sources: it must say it is frozen
and pass ``--self-test`` (spec 043 RF-6, RF-7). The archive goes to
``build/release/``:

* Windows: ``OGR-Data-<v>-windows-x64.zip``, a folder with ``OGR Data.exe``;
* macOS: ``OGR-Data-<v>-macos-arm64.dmg`` with ``OGR Data.app``;
* Linux: ``OGR-Data-<v>-linux-x86_64.tar.gz``, a folder with ``ogr-data``.

Each one carries LICENSE, THIRD-PARTY-NOTICES.md and README.txt (RF-8).
PyInstaller is the ``build`` extra of pyproject.toml.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGING = ROOT / "packaging"
WORK = ROOT / "build" / "freeze"
DIST = WORK / "dist"
RELEASE = ROOT / "build" / "release"
APP_NAME = "OGR Data"
REPOSITORY = "https://github.com/samuelsl27/OGR-Data"
ICON_DIR = ROOT / "ogr_data" / "gui" / "icons" / "app"
PLATFORM_TAGS = {"win32": "windows-x64", "darwin": "macos-arm64", "linux": "linux-x86_64"}
ARCHIVE_SUFFIX = {"win32": ".zip", "darwin": ".dmg", "linux": ".tar.gz"}


def _pyproject() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def version() -> str:
    return _pyproject()["project"]["version"]


def _system(platform: str | None = None) -> str:
    platform = platform or sys.platform
    return "linux" if platform.startswith("linux") else platform


def package_data_files() -> list[tuple[Path, str]]:
    """Every file of ``[tool.setuptools.package-data]``, with the folder it goes to inside the executable."""

    base = ROOT / "ogr_data"
    found: dict[Path, str] = {}
    for pattern in _pyproject()["tool"]["setuptools"]["package-data"]["ogr_data"]:
        for path in sorted(base.glob(pattern)):
            if path.is_file():
                found[path] = path.parent.relative_to(ROOT).as_posix()
    return sorted(found.items())


def exe_name(platform: str | None = None) -> str:
    """``OGR Data`` on Windows and macOS; ``ogr-data`` on Linux, where names with spaces are awkward."""

    return "ogr-data" if _system(platform) == "linux" else APP_NAME


def archive_name(version_: str, platform: str | None = None) -> str:
    system = _system(platform)
    return f"OGR-Data-{version_}-{PLATFORM_TAGS[system]}{ARCHIVE_SUFFIX[system]}"


def check_tag(tag: str) -> str | None:
    """None when ``tag`` is ``v`` + the version of pyproject.toml and of ``ogr_data.__version__``; else why not."""

    declared = version()
    init = (ROOT / "ogr_data" / "__init__.py").read_text(encoding="utf-8")
    module = next((line.split("=", 1)[1].strip().strip("\"'") for line in init.splitlines()
                   if line.startswith("__version__")), None)
    if module != declared:
        return f"pyproject.toml says {declared} and ogr_data.__version__ says {module}"
    if tag != f"v{declared}":
        return f"the tag {tag!r} is not v{declared}, the version of the package"
    return None


# ------------------------------------------------------------------ freeze


def _icns() -> Path:
    """macOS icon from the PNGs of spec 036, with the system's iconutil (no Pillow needed)."""

    iconset = WORK / "ogr-data.iconset"
    shutil.rmtree(iconset, ignore_errors=True)
    iconset.mkdir(parents=True)
    for size in (16, 32, 128, 256, 512):
        shutil.copy(ICON_DIR / f"ogr-data-{size}.png", iconset / f"icon_{size}x{size}.png")
        if size * 2 <= 512:
            shutil.copy(ICON_DIR / f"ogr-data-{size * 2}.png", iconset / f"icon_{size}x{size}@2x.png")
    out = WORK / "ogr-data.icns"
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out)], check=True)
    return out


def freeze() -> Path:
    """Run PyInstaller; return the program folder (Windows, Linux) or the .app (macOS)."""

    system = _system()
    WORK.mkdir(parents=True, exist_ok=True)
    icon = {"win32": ICON_DIR / "ogr-data.ico", "darwin": None, "linux": None}[system]
    if system == "darwin":
        icon = _icns()
    env = {**os.environ, "OGR_DATA_ICON": str(icon) if icon else ""}
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                    "--workpath", str(WORK / "work"), "--distpath", str(DIST),
                    str(PACKAGING / "ogr-data.spec")], cwd=ROOT, env=env, check=True)
    return DIST / (f"{APP_NAME}.app" if system == "darwin" else exe_name())


def executable(bundle: Path) -> Path:
    system = _system()
    if system == "darwin":
        return bundle / "Contents" / "MacOS" / APP_NAME
    return bundle / (f"{APP_NAME}.exe" if system == "win32" else exe_name())


def self_test(program: Path) -> dict:
    """Run ``--self-test`` outside the source tree and return the report; raise if it does not pass."""

    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    env["QT_QPA_PLATFORM"] = "offscreen"
    with tempfile.TemporaryDirectory(prefix="ogr-data-freeze-check-") as folder:
        report_path = Path(folder) / "report.json"
        done = subprocess.run([str(program), "--self-test", str(report_path)], cwd=folder, env=env,
                              capture_output=True, text=True, timeout=600)
        if not report_path.is_file():
            raise SystemExit(f"self-test wrote no report (exit {done.returncode}):\n{done.stdout}\n{done.stderr}")
        report = json.loads(report_path.read_text(encoding="utf-8"))
    for check in report["checks"]:
        print(f"  {'ok  ' if check['ok'] else 'FAIL'} {check['name']}: {check['detail']}")
    if done.returncode != 0 or not report["ok"]:
        raise SystemExit(f"self-test FAILED (exit {done.returncode})\n{json.dumps(report, indent=2)}")
    if not report["frozen"]:
        raise SystemExit("self-test passed, but not in a frozen program: it ran from the sources")
    return report


# ------------------------------------------------------------------ pack


def _documents(folder: Path, version_: str) -> None:
    """LICENSE, the notices of the bundled libraries and README.txt next to the program (RF-8)."""

    shutil.copy(ROOT / "LICENSE", folder / "LICENSE.txt")
    shutil.copy(PACKAGING / "THIRD-PARTY-NOTICES.md", folder / "THIRD-PARTY-NOTICES.md")
    readme = (PACKAGING / "README.txt").read_text(encoding="utf-8")
    readme = readme.replace("{version}", version_).replace("{repository}", REPOSITORY)
    (folder / "README.txt").write_text(readme, encoding="utf-8", newline="\r\n" if _system() == "win32" else "\n")


def pack(bundle: Path) -> Path:
    system = _system()
    version_ = version()
    name = archive_name(version_)
    stem = name.removesuffix(ARCHIVE_SUFFIX[system])
    stage_root = WORK / "stage"
    shutil.rmtree(stage_root, ignore_errors=True)
    stage = stage_root / stem
    RELEASE.mkdir(parents=True, exist_ok=True)
    out = RELEASE / name
    out.unlink(missing_ok=True)
    if system == "darwin":
        stage.mkdir(parents=True)
        shutil.copytree(bundle, stage / bundle.name, symlinks=True)
        (stage / "Applications").symlink_to("/Applications")
        _documents(stage, version_)
        subprocess.run(["hdiutil", "create", "-volname", f"{APP_NAME} {version_}", "-srcfolder", str(stage),
                        "-ov", "-format", "UDZO", str(out)], check=True)
        return out
    shutil.copytree(bundle, stage, symlinks=True)
    _documents(stage, version_)
    if system == "win32":
        shutil.make_archive(str(out).removesuffix(".zip"), "zip", root_dir=stage_root, base_dir=stem)
    else:
        with tarfile.open(out, "w:gz") as archive:
            archive.add(stage, arcname=stem)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check-tag", metavar="TAG", help="only check that TAG is v + the package version")
    options = parser.parse_args(argv)
    if options.check_tag is not None:
        problem = check_tag(options.check_tag)
        print(problem or f"{options.check_tag}: matches the package version")
        return 1 if problem else 0
    bundle = freeze()
    program = executable(bundle)
    print(f"self-test of {program}")
    self_test(program)
    out = pack(bundle)
    print(f"{out} ({out.stat().st_size / 2**20:.0f} MB)")
    if os.environ.get("GITHUB_OUTPUT"):  # spec 043 T4: the workflow uploads this file
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as handle:
            handle.write(f"archive={out}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

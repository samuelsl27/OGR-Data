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

On Windows the same staged folder also becomes two installers (spec 044):
``OGR-Data-<v>-windows-x64-setup.exe`` (Inno Setup) and
``OGR-Data-<v>-windows-x64.msi`` (WiX Toolset v7). They are build tools,
not dependencies of the program:

    python packaging/build.py --installers-only  # rebuild only the installers from the staged folder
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
import uuid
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
WINDOWS = PACKAGING / "windows"
TOOLS = ROOT / "build" / "tools"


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


def installer_names(version_: str) -> tuple[str, str]:
    """The setup .exe and the .msi of spec 044 RF-1."""

    stem = f"OGR-Data-{version_}-{PLATFORM_TAGS['win32']}"
    return f"{stem}-setup.exe", f"{stem}.msi"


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


# ------------------------------------------------------------------ installers (spec 044)


def require_tool(name: str, places: list[Path], how: str) -> Path:
    """The first of ``places`` that exists, else ``name`` on the PATH; stop the build saying ``how`` if neither."""

    for place in places:
        if place.is_file():
            return place
    found = shutil.which(name)
    if found:
        return Path(found)
    raise SystemExit(f"{name} not found (looked on the PATH and in {', '.join(str(p) for p in places)}): {how}")


def _iscc() -> Path:
    # where its installer puts it: for the current user, or for all users (32 or 64-bit Program Files)
    bases = [(os.environ.get("LOCALAPPDATA"), "Programs"), (os.environ.get("ProgramFiles(x86)"), ""),
             (os.environ.get("ProgramFiles"), "")]
    places = [Path(folder) / sub / "Inno Setup 6" / "ISCC.exe" for folder, sub in bases if folder]
    return require_tool("ISCC", places, "install Inno Setup 6 (https://jrsoftware.org/isdl.php, "
                        "or: winget install JRSoftware.InnoSetup)")


def _staged_folder(version_: str) -> Path:
    stage = WORK / "stage" / archive_name(version_).removesuffix(ARCHIVE_SUFFIX[_system()])
    if not (stage / f"{APP_NAME}.exe").is_file():
        raise SystemExit(f"no staged program in {stage}: run packaging/build.py first")
    return stage


def _windows_module(name: str):
    """A helper module of packaging/windows (msi_tools, branding)."""

    sys.path.insert(0, str(WINDOWS))
    try:
        return __import__(name)
    finally:
        sys.path.remove(str(WINDOWS))


def wizard_images() -> dict:
    """Spec 045: the OGR Data icon for both wizards, drawn now from the icon of spec 036."""

    return _windows_module("branding").make_images(WORK / "branding")


def build_setup_exe(stage: Path, version_: str) -> Path:
    """Inno Setup: the installer with the wizard (spec 044 RF-1 to RF-6, RF-9, RF-10, RF-14)."""

    out = RELEASE / installer_names(version_)[0]
    out.unlink(missing_ok=True)
    RELEASE.mkdir(parents=True, exist_ok=True)
    images = wizard_images()
    subprocess.run([str(_iscc()), "/Q", f"/DAppVersion={version_}", f"/DSourceDir={stage}",
                    f"/DOutputDir={RELEASE}", f"/DOutputName={out.stem}", f"/DIconFile={ICON_DIR / 'ogr-data.ico'}",
                    "/DWizardImages=" + ",".join(str(p) for p in images["inno_side"]),
                    "/DWizardSmallImages=" + ",".join(str(p) for p in images["inno_small"]),
                    str(WINDOWS / "ogr-data.iss")], check=True)
    return out


WIX_VERSION = "7.0.1"  # the CLI and its UI extension must be the same version
WIX_EULA = "wix7"  # the owner accepted the WiX v7 EULA on 2026-12-07 (spec 044)
MSI_CULTURES = (("en-US", 1033), ("es-ES", 3082))  # English is the package; Spanish its transform (RF-3)
# A fixed namespace: the ProductCode of a version is always the same, and different for each version.
PRODUCT_CODE_NAMESPACE = uuid.UUID("748F8AF0-FAAE-4D4E-9B35-E2F8817169C4")


def product_code(version_: str) -> str:
    """The ProductCode of a version: the same in both language builds, so the transform holds only texts."""

    return str(uuid.uuid5(PRODUCT_CODE_NAMESPACE, f"OGR Data {version_}")).upper()


def license_rtf(text: str) -> str:
    """The licence as RTF, for the licence page of the .msi wizard (spec 044 RF-14)."""

    def escape(line: str) -> str:
        line = line.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
        return "".join(c if ord(c) < 128 else f"\\u{ord(c) if ord(c) < 32768 else ord(c) - 65536}?" for c in line)

    body = "\\par\n".join(escape(line) for line in text.splitlines())
    return "{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0\\fmodern Consolas;}}\\f0\\fs16\n" + body + "\\par\n}\n"


def _wix() -> tuple[Path, dict]:
    """The wix CLI and the environment to run it (a .NET from build/tools when it was installed there)."""

    home = Path(os.environ.get("USERPROFILE", "~")).expanduser()
    wix = require_tool("wix", [TOOLS / "wix" / "wix.exe", home / ".dotnet" / "tools" / "wix.exe"],
                       f"install WiX Toolset {WIX_VERSION} (dotnet tool install --global wix --version {WIX_VERSION})")
    env = dict(os.environ)
    if (TOOLS / "dotnet" / "dotnet.exe").is_file() and not env.get("DOTNET_ROOT"):
        env["DOTNET_ROOT"] = str(TOOLS / "dotnet")
    env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    return wix, env


def build_msi(stage: Path, version_: str) -> Path:
    """WiX: the Windows Installer package, English with the Spanish transform embedded (spec 044)."""

    msi_tools = _windows_module("msi_tools")
    images = wizard_images()
    wix, env = _wix()
    work = WORK / "msi"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    # the extension cache goes to work/.wix, not to the user's profile
    subprocess.run([str(wix), "extension", "add", "-acceptEula", WIX_EULA, f"WixToolset.UI.wixext/{WIX_VERSION}"],
                   cwd=work, env=env, check=True)
    rtf = work / "LICENSE.rtf"
    rtf.write_text(license_rtf((ROOT / "LICENSE").read_text(encoding="utf-8")), encoding="ascii")
    built = {}
    for culture, language in MSI_CULTURES:
        out = work / f"{culture}.msi"
        subprocess.run([str(wix), "build", "-acceptEula", WIX_EULA, "-nologo", "-arch", "x64",
                        "-ext", f"WixToolset.UI.wixext/{WIX_VERSION}", "-culture", culture,
                        "-loc", str(WINDOWS / f"{culture}.wxl"),
                        "-d", f"AppVersion={version_}", "-d", f"ProductCode={{{product_code(version_)}}}",
                        "-d", f"Language={language}", "-d", f"SourceDir={stage}",
                        "-d", f"IconFile={ICON_DIR / 'ogr-data.ico'}", "-d", f"LicenseRtf={rtf}",
                        "-d", f"BannerBmp={images['msi_banner']}", "-d", f"DialogBmp={images['msi_dialog']}",
                        "-cabcache", str(work / "cabs"), "-pdbtype", "none",
                        str(WINDOWS / "ogr-data.wxs"), "-o", str(out)], cwd=work, env=env, check=True)
        # spec 044 RF-12: WiX's perUserOrMachine scope sets MSIINSTALLPERUSER=1, so a silent install
        # would be per-user; without it, ALLUSERS=2 installs for all users unless MSIINSTALLPERUSER=1
        # is given, and the wizard's scope dialog sets it when "just for you" is chosen
        msi_tools.remove_property(out, "MSIINSTALLPERUSER")
        built[culture] = out
    msi_tools.embed_language(built["en-US"], built["es-ES"], msi_tools.spanish_lcids())
    out = RELEASE / installer_names(version_)[1]
    RELEASE.mkdir(parents=True, exist_ok=True)
    shutil.copy(built["en-US"], out)
    return out


def installers(stage: Path) -> list[Path]:
    """Both Windows installers from the staged folder of the .zip."""

    version_ = version()
    return [build_setup_exe(stage, version_), build_msi(stage, version_)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check-tag", metavar="TAG", help="only check that TAG is v + the package version")
    parser.add_argument("--installers-only", action="store_true",
                        help="Windows: only build the installers, from the folder staged by a previous run")
    options = parser.parse_args(argv)
    if options.check_tag is not None:
        problem = check_tag(options.check_tag)
        print(problem or f"{options.check_tag}: matches the package version")
        return 1 if problem else 0
    if options.installers_only:
        if _system() != "win32":
            raise SystemExit("the installers are built on Windows")
        stage = _staged_folder(version())
        _documents(stage, version())  # README, LICENSE and notices as they are now
        outputs = installers(stage)
    else:
        bundle = freeze()
        program = executable(bundle)
        print(f"self-test of {program}")
        self_test(program)
        outputs = [pack(bundle)]
        if _system() == "win32":  # spec 044: the installers, from the folder of the .zip
            outputs += installers(_staged_folder(version()))
    for out in outputs:
        print(f"{out} ({out.stat().st_size / 2**20:.0f} MB)")
    if os.environ.get("GITHUB_OUTPUT"):  # spec 043 T4, spec 044: the workflow uploads these files
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as handle:
            handle.write("archive<<EOF\n" + "\n".join(str(out) for out in outputs) + "\nEOF\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 044: the Windows installers (.exe and .msi) and the project given on the command line.

The installers themselves are installed, self-tested and uninstalled by
packaging/check_installers.py (RF-13), on this PC and in the release
workflow; these tests check the program side (RF-7, RF-8), what the
installer sources declare, and the language transform of the .msi.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = ROOT / "packaging" / "windows"


def _module(name: str, path: Path):
    """A script of packaging/, which is not part of the package."""

    import importlib.util

    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _build():
    return _module("ogr_data_build", ROOT / "packaging" / "build.py")


def _window():
    from PySide6.QtWidgets import QApplication

    from ogr_data.gui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    w.show()
    app.processEvents()
    return app, w


def _close(w) -> None:
    w.ask_unsaved = lambda: "discard"
    w.close()
    w.deleteLater()


# ------------------------------------------------------------------ RF-7, RF-8: the program


def test_project_argument() -> None:
    """RF-7: the first argument that is not an option is the project; options are not projects."""

    from ogr_data.__main__ import project_argument

    exe = "OGR Data.exe"
    assert project_argument([exe]) is None
    assert project_argument([exe, r"C:\Mis proyectos\Talud ñ.ogrdata"]) == r"C:\Mis proyectos\Talud ñ.ogrdata"
    assert project_argument([exe, "-platform", "offscreen"]) is None  # Qt's own options and their values
    assert project_argument([exe, "--style", "fusion", "a.ogrdata"]) == "a.ogrdata"
    assert project_argument([exe, "-reverse", "a.ogrdata"]) == "a.ogrdata"
    assert project_argument([exe, "a.ogrdata", "b.ogrdata"]) == "a.ogrdata"


def test_open_from_command_line_opens_the_project() -> None:
    """RF-7: as File > Open: the project, its path in the title and first in Recent Projects."""

    from ogr_data.gui.settings import app_settings

    app, w = _window()
    folder = tempfile.mkdtemp()
    try:
        app_settings().remove("recent_projects")
        path = os.path.join(folder, "Talud de prueba ñ.ogrdata")
        w._project.materials[0].name = "Granito 044"
        assert w.save_project_to(path)
        w._new_project(confirm=False)
        assert w._file_path is None
        app2, w2 = _window()
        try:
            assert w2.open_from_command_line(path) is True
            assert w2._file_path == os.path.abspath(path)
            assert w2._project.materials[0].name == "Granito 044"
            assert "Talud de prueba ñ.ogrdata" in w2.windowTitle()
            assert w2.recent_projects()[0] == path
        finally:
            _close(w2)
    finally:
        app_settings().remove("recent_projects")
        _close(w)


def test_open_from_command_line_missing_file() -> None:
    """RF-8: a path that does not exist: a new project and the reason in the status bar."""

    from ogr_data.gui.settings import app_settings

    app, w = _window()
    try:
        app_settings().remove("recent_projects")
        missing = os.path.join(tempfile.mkdtemp(), "no existe.ogrdata")
        assert w.open_from_command_line(missing) is False
        assert w._file_path is None
        assert "no existe.ogrdata" in w.statusBar().currentMessage()
        assert "Recent" not in w.statusBar().currentMessage()  # it never was a recent project
        assert missing not in w.recent_projects()
    finally:
        app_settings().remove("recent_projects")
        _close(w)


def test_open_from_command_line_damaged_file() -> None:
    """RF-8: a file that cannot be read: File > Open's warning, and the window keeps a new project."""

    from PySide6.QtWidgets import QMessageBox

    app, w = _window()
    said = []
    original = QMessageBox.warning
    QMessageBox.warning = staticmethod(lambda parent, title, text, *a, **k: said.append((title, text)))
    try:
        path = os.path.join(tempfile.mkdtemp(), "roto.ogrdata")
        Path(path).write_text("{ esto no es JSON", encoding="utf-8")
        assert w.open_from_command_line(path) is False
        assert w._file_path is None
        assert len(said) == 1 and said[0][0] == "Open failed"
    finally:
        QMessageBox.warning = original
        _close(w)


def test_missing_file_message_is_translated() -> None:
    """RF-8, rule 2: the new message has its Spanish."""

    from ogr_data.gui import i18n

    try:
        i18n.set_language("es")
        assert i18n.tr("{0} not found: a new project is open instead.") != "{0} not found: a new project is open instead."
    finally:
        i18n.set_language("en")


# ------------------------------------------------------------------ RF-1: file names and tools


def test_installer_names() -> None:
    """RF-1: the setup .exe and the .msi next to the portable .zip, with the version in the name."""

    build = _build()
    assert build.installer_names("0.1.2") == ("OGR-Data-0.1.2-windows-x64-setup.exe", "OGR-Data-0.1.2-windows-x64.msi")
    assert build.archive_name("0.1.2", "win32") == "OGR-Data-0.1.2-windows-x64.zip"


def test_missing_tool_says_what_to_install() -> None:
    """RF-1: without Inno Setup or WiX, the build stops and says which tool and where to get it."""

    build = _build()
    try:
        build.require_tool("no-such-tool-044", [Path(tempfile.mkdtemp()) / "nothing.exe"], "install it from X")
    except SystemExit as exc:
        assert "no-such-tool-044" in str(exc) and "install it from X" in str(exc)
    else:
        raise AssertionError("a missing tool must stop the build")


# ------------------------------------------------------------------ the Inno Setup script (.exe)


def _iss() -> dict[str, list[str]]:
    """Sections of the Inno Setup script, each a list of its non-comment lines."""

    text = (WINDOWS / "ogr-data.iss").read_text(encoding="utf-8-sig")
    sections: dict[str, list[str]] = {}
    current = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(";") or line.startswith("//"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return sections


def _setup_directives() -> dict[str, str]:
    return dict(line.split("=", 1) for line in _iss()["Setup"])


def test_inno_install_mode_dialog() -> None:
    """RF-2, RF-12: the wizard asks all users / only me; silent installs go to all users unless /CURRENTUSER."""

    setup = _setup_directives()
    assert setup["PrivilegesRequired"] == "admin"  # the default mode, also of a silent install (RF-12)
    assert "dialog" in setup["PrivilegesRequiredOverridesAllowed"].split()
    assert "commandline" in setup["PrivilegesRequiredOverridesAllowed"].split()
    assert setup["DefaultDirName"].startswith("{autopf}")  # Program Files or the user's Programs folder


def test_the_publisher_is_the_author_and_no_institution() -> None:
    """The university is only where the author does the doctorate (the owner, 2026-12-25)."""

    assert _setup_directives()["AppPublisher"] == "Samuel Sáez López"
    wxs = (ROOT / "packaging" / "windows" / "ogr-data.wxs").read_text(encoding="utf-8")
    checker = (ROOT / "packaging" / "check_installers.py").read_text(encoding="utf-8")
    assert 'Manufacturer="Samuel Sáez López"' in wxs and 'PUBLISHER = "Samuel Sáez López"' in checker
    for name in ("CITATION.cff", "packaging/README.txt"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "Cartagena" not in text and "UPCT" not in text, name


def test_inno_language_follows_windows() -> None:
    """RF-3: no language question; Windows' interface language decides; English first (the fallback)."""

    setup = _setup_directives()
    assert setup["ShowLanguageDialog"] == "no" and setup["LanguageDetectionMethod"] == "uilanguage"
    languages = _iss()["Languages"]
    assert len(languages) == 2
    assert 'Name: "en"' in languages[0] and "Default.isl" in languages[0]
    assert 'Name: "es"' in languages[1] and "Spanish.isl" in languages[1]
    messages = _iss()["CustomMessages"]
    for key in ("ProjectFileType", "NewerInstalled"):
        assert any(m.startswith(f"en.{key}=") for m in messages) and any(m.startswith(f"es.{key}=") for m in messages)


def test_inno_shortcuts_and_licence() -> None:
    """RF-4, RF-5, RF-14: Start menu always, desktop only when ticked, the AGPL shown, the staged folder installed."""

    sections = _iss()
    tasks = sections["Tasks"]
    assert len(tasks) == 1 and "desktopicon" in tasks[0] and "unchecked" in tasks[0]
    icons = sections["Icons"]
    assert any(i.startswith('Name: "{autoprograms}') and "Tasks:" not in i for i in icons)
    assert any(i.startswith('Name: "{autodesktop}') and "Tasks: desktopicon" in i for i in icons)
    assert _setup_directives()["LicenseFile"] == r"{#SourceDir}\LICENSE.txt"
    assert any(r"{#SourceDir}\*" in f and "recursesubdirs" in f for f in sections["Files"])


def test_inno_ogrdata_association() -> None:
    """RF-6, RF-11: .ogrdata -> OGRData.Project -> "OGR Data.exe" "%1", in the install mode's hive, removed on uninstall."""

    registry = _iss()["Registry"]
    assert all(r.startswith("Root: HKA;") for r in registry)
    by_key = {r.split('Subkey: "', 1)[1].split('"', 1)[0]: r for r in registry}
    assert 'ValueData: "{#ProgId}"' in by_key[r"Software\Classes\.ogrdata"]
    assert "uninsdeletevalue" in by_key[r"Software\Classes\.ogrdata"]
    assert "uninsdeletekey" in by_key[r"Software\Classes\{#ProgId}"]
    command = by_key[r"Software\Classes\{#ProgId}\shell\open\command"]
    assert r'"""{app}\{#ExeName}"" ""%1"""' in command
    assert _setup_directives()["ChangesAssociations"] == "yes"
    text = (WINDOWS / "ogr-data.iss").read_text(encoding="utf-8-sig")
    assert '#define ProgId "OGRData.Project"' in text


def test_inno_upgrade_and_downgrade() -> None:
    """RF-9, RF-10: a fixed AppId (a new version replaces the old) and a refusal over a newer one."""

    text = (WINDOWS / "ogr-data.iss").read_text(encoding="utf-8-sig")
    assert '#define AppGuid "7F47095F-B48B-4D33-B275-3B3369294EB4"' in text
    assert _setup_directives()["AppId"] == "{{{#AppGuid}}"
    assert r"Uninstall\{{#AppGuid}}_is1" in text
    assert "function InitializeSetup" in text and "ComparePackedVersion(Installed, Mine) > 0" in text
    assert "NewerVersionIn(HKLM64, Found) or NewerVersionIn(HKCU, Found)" in text


# ------------------------------------------------------------------ RF-3: the language transform of the .msi


def _msi_tools():
    if sys.platform != "win32":
        import unittest

        raise unittest.SkipTest("Windows Installer databases (msi.dll) exist only on Windows")
    return _module("ogr_data_msi_tools", WINDOWS / "msi_tools.py")


def test_spanish_lcids() -> None:
    """RF-3: every Spanish variant (any sublanguage), and nothing else."""

    lcids = _msi_tools().spanish_lcids()
    assert {1034, 3082, 2058, 11274, 22538} <= set(lcids)  # es-ES (both sorts), es-MX, es-AR, es-419
    assert all(lcid & 0x3FF == 0x0A for lcid in lcids) and len(set(lcids)) == len(lcids) == 22
    assert 1033 not in lcids


def test_language_transform_round_trip() -> None:
    """RF-3: the Spanish package's difference is embedded once per Spanish LCID and the Template lists them."""

    msi = _msi_tools()
    folder = Path(tempfile.mkdtemp())
    base, spanish = folder / "en.msi", folder / "es.msi"
    msi.create_minimal(base, 1033, "Project file")
    msi.create_minimal(spanish, 3082, "Archivo de proyecto")
    assert msi.template(base) == "x64;1033" and msi.storages(base) == []
    msi.embed_language(base, spanish, msi.spanish_lcids())
    assert sorted(msi.storages(base)) == sorted(str(lcid) for lcid in msi.spanish_lcids())
    platform, languages = msi.template(base).split(";")
    assert platform == "x64"
    listed = languages.split(",")
    assert listed[0] == "1033"  # English is the package's own language, the fallback
    assert set(listed[1:]) == {str(lcid) for lcid in msi.spanish_lcids()}
    # the base package itself stays English
    assert msi.property_value(base, "ProductLanguage") == "1033"
    assert msi.property_value(base, "ProductName") == "Project file"


# ------------------------------------------------------------------ the WiX package (.msi)

_WXS = "{http://wixtoolset.org/schemas/v4/wxs}"
_WXL = "{http://wixtoolset.org/schemas/v4/wxl}"


def _wxs():
    import xml.etree.ElementTree as ET

    return ET.parse(WINDOWS / "ogr-data.wxs").getroot()


def _package():
    return _wxs().find(f"{_WXS}Package")


def test_msi_install_mode() -> None:
    """RF-2, RF-12: one package for both modes with WixUI_Advanced's scope dialog, all users by default."""

    package = _package()
    assert package.get("Scope") == "perUserOrMachine"
    ui = package.find("{http://wixtoolset.org/schemas/v4/wxs/ui}WixUI")
    assert ui is not None and ui.get("Id") == "WixUI_Advanced"
    properties = {p.get("Id"): p.get("Value") for p in package.findall(f"{_WXS}Property")}
    assert properties["WixAppFolder"] == "WixPerMachineFolder"  # the scope preselected, and the silent one
    folder = package.find(f"{_WXS}SetProperty")
    assert folder.get("Id") == "WixPerUserFolder" and folder.get("Value").startswith("[LocalAppDataFolder]Programs")
    # build.py removes the MSIINSTALLPERUSER=1 that WiX puts for this scope (RF-12)
    source = (ROOT / "packaging" / "build.py").read_text(encoding="utf-8")
    assert 'remove_property(out, "MSIINSTALLPERUSER")' in source


def test_msi_upgrade_and_downgrade() -> None:
    """RF-9, RF-10: a fixed UpgradeCode, a ProductCode per version (the same in both languages), no downgrade."""

    package = _package()
    assert package.get("UpgradeCode") == "748F8AF0-FAAE-4D4E-9B35-E2F8817169C4"
    assert package.get("ProductCode") == "$(var.ProductCode)"
    upgrade = package.find(f"{_WXS}MajorUpgrade")
    assert upgrade.get("DowngradeErrorMessage") == "!(loc.NewerInstalled)"
    # an upgrade finds the installed copy whatever its language (the transform changes ProductLanguage)
    assert upgrade.get("IgnoreLanguage") == "yes"
    build = _build()
    assert build.product_code("0.1.2") == build.product_code("0.1.2") != build.product_code("0.1.3")


def test_msi_shortcuts_association_and_licence() -> None:
    """RF-4, RF-5, RF-6, RF-14: Start menu always, desktop off by default, "%1", the licence page."""

    package = _package()
    features = {f.get("Id"): f for f in package.findall(f"{_WXS}Feature")}
    assert features["Main"].get("Level") == "1" and features["Main"].get("AllowAbsent") == "no"
    assert int(features["DesktopShortcut"].get("Level")) > 1  # above INSTALLLEVEL: off unless chosen
    main = {c.get("Id") for c in features["Main"].findall(f"{_WXS}ComponentRef")}
    assert {"MainExecutable", "StartMenuShortcut"} <= main
    exe = next(c for c in package.iter(f"{_WXS}Component") if c.get("Id") == "MainExecutable")
    progid = exe.find(f"{_WXS}ProgId")
    assert progid.get("Id") == "OGRData.Project" and progid.get("Advertise") == "no"
    assert progid.get("Description") == "!(loc.ProjectFileType)"
    extension = progid.find(f"{_WXS}Extension")
    assert extension.get("Id") == "ogrdata"
    assert extension.find(f"{_WXS}Verb").get("Argument") == '"%1"'
    variable = package.find(f"{_WXS}WixVariable")
    assert variable.get("Id") == "WixUILicenseRtf"
    # the settings' key (QSettings) is never an installer key path, so uninstalling keeps them (RF-11)
    for value in package.iter(f"{_WXS}RegistryValue"):
        assert "OGR-Data" not in value.get("Key")


def test_msi_texts_in_both_languages() -> None:
    """RF-3: the two localizations have the same keys, and every !(loc.X) of the package has its text."""

    import re
    import xml.etree.ElementTree as ET

    keys = {}
    for culture in ("en-US", "es-ES"):
        root = ET.parse(WINDOWS / f"{culture}.wxl").getroot()
        assert root.get("Culture") == culture
        keys[culture] = {s.get("Id"): s.get("Value") for s in root.findall(f"{_WXL}String")}
    assert set(keys["en-US"]) == set(keys["es-ES"])
    used = set(re.findall(r"!\(loc\.(\w+)\)", (WINDOWS / "ogr-data.wxs").read_text(encoding="utf-8")))
    assert used == set(keys["en-US"]), used ^ set(keys["en-US"])
    assert all(keys["en-US"][k] != keys["es-ES"][k] for k in keys["en-US"])


def test_licence_rtf() -> None:
    """RF-14: the licence page of the .msi is the LICENSE file, escaped as RTF."""

    rtf = _build().license_rtf("GNU {AFFERO}\\ Sáez\nline two")
    assert rtf.startswith(r"{\rtf1") and rtf.rstrip().endswith("}")
    assert r"GNU \{AFFERO\}\\ S\u225?ez\par" in rtf and "line two" in rtf
    licence = _build().license_rtf((ROOT / "LICENSE").read_text(encoding="utf-8"))
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in licence
    licence.encode("ascii")  # RTF with \u escapes: plain ASCII

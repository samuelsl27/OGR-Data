# SPDX-License-Identifier: AGPL-3.0-or-later
# PyInstaller spec of OGR Data (spec 043). Run it through packaging/build.py,
# which sets OGR_DATA_ICON and checks the result. One folder (onedir): Qt and
# PySide6 stay as separate, replaceable shared libraries (LGPL-3).
# -*- mode: python -*-

import importlib.util
import os
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("ogr_data_build", Path(SPECPATH) / "build.py")
ogr_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ogr_build)

ROOT = ogr_build.ROOT
NAME = ogr_build.exe_name()
ICON = os.environ.get("OGR_DATA_ICON") or None
VERSION = ogr_build.version()

# Never imported by the window: the MCP server is installed with pip (spec 043),
# and the rest are libraries some hooks drag in.
EXCLUDES = ["tkinter", "mcp", "ogr_data.mcp_server", "pytest", "IPython", "PyQt5", "PyQt6", "PySide2",
            "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtQuick", "PySide6.QtQml",
            "PySide6.Qt3DCore", "PySide6.QtMultimedia", "PySide6.QtCharts", "PySide6.QtDataVisualization"]

a = Analysis(
    [str(Path(SPECPATH) / "launcher.py")],
    pathex=[str(ROOT)],
    datas=[(str(path), folder) for path, folder in ogr_build.package_data_files()],
    hiddenimports=["ogr_data.gui.selftest"],
    excludes=EXCLUDES,
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name=NAME, console=False, icon=ICON,
          upx=False, debug=False, strip=False)
coll = COLLECT(exe, a.binaries, a.datas, name=NAME, upx=False, strip=False)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{ogr_build.APP_NAME}.app",
        icon=ICON,
        bundle_identifier="org.opengeorock.ogrdata",
        version=VERSION,
        info_plist={"CFBundleShortVersionString": VERSION, "NSHighResolutionCapable": True,
                    "NSHumanReadableCopyright": "© 2026 Samuel Sáez López — AGPL-3.0-or-later"},
    )

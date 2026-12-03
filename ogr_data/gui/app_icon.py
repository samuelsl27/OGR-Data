# SPDX-License-Identifier: AGPL-3.0-or-later
"""The OGR Data icon: window, dialogs, taskbar (spec 036).

The icon set is the suite's (OpenGeoRock icons, round 5, November 2026):
a binary-code specimen broken by shear. Small sizes are not scaled down:
the 16, 24 and 32 px files are their own pixel-fitted masters, so the icon
is built from every PNG and Qt picks the closest one instead of shrinking
the 256 px drawing into a blur. ``ogr-data.ico`` (Windows) and
``ogr-data.svg`` (the master) travel with them for packaging.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon

ICON_DIR = Path(__file__).parent / "icons" / "app"
SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512)

#: Windows groups taskbar buttons by this id; without one, the window is
#: shown as python.exe, with Python's icon instead of ours.
APP_USER_MODEL_ID = "OpenGeoRock.OGRData"


def icon_file(size: int) -> Path:
    return ICON_DIR / f"ogr-data-{size}.png"


def app_icon() -> QIcon:
    """The program icon, with one pixmap per drawn size."""

    icon = QIcon()
    for size in SIZES:
        icon.addFile(str(icon_file(size)), QSize(size, size))
    return icon


def set_windows_app_id() -> bool:
    """Give the process its own taskbar identity on Windows (no-op elsewhere).

    Returns whether it was set; a failure only leaves Python's taskbar
    icon, so it never stops the program from starting.
    """

    if sys.platform != "win32":
        return False
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except (AttributeError, OSError):
        return False
    return True

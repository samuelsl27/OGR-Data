# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 036: the program icon (window, dialogs, taskbar) from the suite's icon set."""

from __future__ import annotations

import os
import struct
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def test_icon_files_are_the_suite_set():
    """RF-1: every size, the Windows .ico and the master SVG are in the package."""

    from ogr_data.gui.app_icon import ICON_DIR, SIZES, icon_file

    for size in SIZES:
        path = icon_file(size)
        assert path.is_file(), path
        with path.open("rb") as handle:
            head = handle.read(24)
        assert head[:8] == b"\x89PNG\r\n\x1a\n", path
        width, height = struct.unpack(">II", head[16:24])
        assert (width, height) == (size, size), (path, width, height)
    ico = (ICON_DIR / "ogr-data.ico").read_bytes()
    assert ico[:4] == b"\x00\x00\x01\x00" and struct.unpack("<H", ico[4:6])[0] >= 4  # ICONDIR with several sizes
    assert (ICON_DIR / "ogr-data.svg").read_text(encoding="utf-8").lstrip().startswith("<svg")


def test_icon_files_are_packaged():
    """RF-1: an installed (non-editable) copy carries them too."""

    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    for pattern in ('"gui/icons/app/*.png"', '"gui/icons/app/*.ico"', '"gui/icons/app/*.svg"'):
        assert pattern in text, pattern


def test_small_sizes_use_their_own_masters():
    """RF-2: at 16, 24 and 32 px Qt draws the pixel-fitted file, not the 256 px drawing shrunk."""

    _app()
    from PySide6.QtCore import QSize
    from PySide6.QtGui import QImage, QPixmap

    from ogr_data.gui.app_icon import app_icon, icon_file

    icon = app_icon()
    assert not icon.isNull()
    available = {(s.width(), s.height()) for s in icon.availableSizes()}
    for size in (16, 24, 32, 256):
        assert (size, size) in available, size
    for size in (16, 24, 32):
        drawn = icon.pixmap(QSize(size, size)).toImage().convertToFormat(QImage.Format.Format_ARGB32)
        # through QPixmap, as the icon does: a raw QImage differs by premultiplication
        # rounding in a semi-transparent pixel (1 of 1024 at 32 px)
        master = QPixmap(str(icon_file(size))).toImage().convertToFormat(QImage.Format.Format_ARGB32)
        assert drawn.size() == master.size()
        assert drawn == master, size


def test_main_window_has_the_icon():
    """RF-3: the window shows it even when built outside ``python -m ogr_data``."""

    _app()
    from ogr_data.gui.main_window import MainWindow

    window = MainWindow()
    try:
        icon = window.windowIcon()
        assert not icon.isNull()
        assert any(s.width() == 16 for s in icon.availableSizes())
    finally:
        window.hide()
        window.deleteLater()


def test_main_sets_the_application_icon_and_taskbar_id():
    """RF-3, RF-4: __main__ gives the application the icon (dialogs inherit it) and, on Windows, its own taskbar id."""

    source = (ROOT / "ogr_data" / "__main__.py").read_text(encoding="utf-8")
    assert "app.setWindowIcon(app_icon())" in source
    assert source.index("set_windows_app_id()") < source.index("QApplication(sys.argv)")

    from ogr_data.gui import app_icon as module

    assert module.APP_USER_MODEL_ID == "OpenGeoRock.OGRData"
    assert module.set_windows_app_id() is (sys.platform == "win32")

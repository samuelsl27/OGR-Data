# SPDX-License-Identifier: AGPL-3.0-or-later
"""Qt stylesheet themes for OGR Data — the OGR-Slip2D design language.

The sheets adapt the suite tokens from OGR-Slip2D ``ogr_gui/themes``
(same author and license, with attribution): QGIS-inspired light and
dark palettes, accent #4a90d9, selection #b9d7f7 (light).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QApplication

_LIGHT = """
QMainWindow, QDialog {
    background-color: #f3f3f3;
    color: #202020;
}
QMenuBar {
    background-color: #e9e9e9;
    color: #202020;
    spacing: 3px;
    padding: 2px 6px;
    border-bottom: 1px solid #c0c0c0;
}
QMenuBar::item { padding: 4px 10px; background: transparent; border-radius: 3px; }
QMenuBar::item:selected { background-color: #d7e8ff; }
QMenu {
    background-color: #ffffff;
    color: #202020;
    border: 1px solid #a0a0a0;
    padding: 4px;
}
QMenu::item { padding: 5px 22px; border-radius: 3px; }
QMenu::item:selected { background-color: #d7e8ff; }
QMenu::item:disabled { color: #a0a0a0; }
QMenu::separator { height: 1px; background: #d0d0d0; margin: 4px 6px; }
QToolBar {
    background-color: #e9e9e9;
    border-bottom: 1px solid #c0c0c0;
    spacing: 2px;
    padding: 2px;
}
QToolButton {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 3px;
    padding: 4px;
    margin: 1px;
}
QToolButton:hover { background-color: #d7e8ff; border-color: #8fb9e0; }
QToolButton:pressed, QToolButton:checked { background-color: #b9d7f7; border-color: #6aa3d5; }
QStatusBar { background-color: #e9e9e9; color: #202020; border-top: 1px solid #c0c0c0; }
QDockWidget::title { background: #dbdbdb; padding: 4px; border-bottom: 1px solid #bcbcbc; }
QTreeView, QListView, QTableView {
    background-color: #ffffff;
    alternate-background-color: #f6f9fc;
    selection-background-color: #b9d7f7;
    selection-color: #000000;
    gridline-color: #dedede;
}
QTreeView::indicator, QListView::indicator, QTableView::indicator {
    width: 11px;
    height: 11px;
    border: 1px solid #b0b0b0;
    border-radius: 2px;
    background-color: #ffffff;
}
QTreeView::indicator:checked, QListView::indicator:checked, QTableView::indicator:checked {
    background-color: #4a90d9;
    border-color: #4a90d9;
}
QHeaderView::section {
    background-color: #ececec;
    padding: 4px 6px;
    border: 1px solid #d0d0d0;
    font-weight: 500;
}
QPushButton {
    background-color: #f7f7f7;
    border: 1px solid #b0b0b0;
    padding: 5px 14px;
    border-radius: 3px;
}
QPushButton:hover { background-color: #e8f1fb; }
QPushButton:pressed { background-color: #c9dff7; }
QPushButton:default { border: 2px solid #4a90d9; }
QPushButton:disabled { color: #a0a0a0; }
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QPlainTextEdit, QTextEdit {
    background-color: #ffffff;
    border: 1px solid #b0b0b0;
    padding: 3px 5px;
    border-radius: 2px;
    selection-background-color: #b9d7f7;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #4a90d9;
}
QGroupBox {
    border: 1px solid #c0c0c0;
    border-radius: 4px;
    margin-top: 10px;
    padding-top: 8px;
    font-weight: 500;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: #40607a;
}
QGroupBox::title:disabled { color: #a0a0a0; }
QTabWidget::pane { border: 1px solid #c0c0c0; background: #ffffff; }
QTabBar::tab {
    background: #e4e4e4;
    padding: 5px 14px;
    border: 1px solid #c0c0c0;
    border-bottom: none;
    border-top-left-radius: 3px;
    border-top-right-radius: 3px;
}
QTabBar::tab:selected { background: #ffffff; font-weight: 500; }
QScrollBar:vertical { background: #e9e9e9; width: 12px; margin: 0; }
QScrollBar::handle:vertical { background: #b6b6b6; border-radius: 6px; min-height: 20px; }
QScrollBar::handle:vertical:hover { background: #8fb9e0; }
QScrollBar:horizontal { background: #e9e9e9; height: 12px; margin: 0; }
QScrollBar::handle:horizontal { background: #b6b6b6; border-radius: 6px; min-width: 20px; }
QScrollBar::handle:horizontal:hover { background: #8fb9e0; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QToolTip {
    background-color: #fffddc;
    color: #202020;
    border: 1px solid #a08030;
    padding: 4px;
}
"""

_DARK = """
QMainWindow, QDialog {
    background-color: #2b2b2b;
    color: #e0e0e0;
}
QMenuBar {
    background-color: #3a3a3a;
    color: #e0e0e0;
    spacing: 3px;
    padding: 2px 6px;
    border-bottom: 1px solid #1e1e1e;
}
QMenuBar::item { padding: 4px 10px; background: transparent; border-radius: 3px; }
QMenuBar::item:selected { background-color: #505a70; }
QMenu {
    background-color: #353535;
    color: #e0e0e0;
    border: 1px solid #1e1e1e;
    padding: 4px;
}
QMenu::item { padding: 5px 22px; border-radius: 3px; }
QMenu::item:selected { background-color: #4a5a75; }
QMenu::item:disabled { color: #7a7a7a; }
QMenu::separator { height: 1px; background: #505050; margin: 4px 6px; }
QToolBar {
    background-color: #3a3a3a;
    border-bottom: 1px solid #1e1e1e;
    spacing: 2px;
    padding: 2px;
}
QToolButton {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 3px;
    padding: 4px;
    margin: 1px;
}
QToolButton:hover { background-color: #505a70; border-color: #6a85b0; }
QToolButton:pressed, QToolButton:checked { background-color: #4a5a75; border-color: #6a85b0; }
QStatusBar { background-color: #3a3a3a; color: #e0e0e0; border-top: 1px solid #1e1e1e; }
QDockWidget::title { background: #404040; padding: 4px; border-bottom: 1px solid #505050; }
QTreeView, QListView, QTableView {
    background-color: #353535;
    color: #e0e0e0;
    alternate-background-color: #3d3d3d;
    selection-background-color: #4a5a75;
    selection-color: #ffffff;
    gridline-color: #505050;
}
QTreeView::indicator, QListView::indicator, QTableView::indicator {
    width: 11px;
    height: 11px;
    border: 1px solid #555;
    border-radius: 2px;
    background-color: #353535;
}
QTreeView::indicator:checked, QListView::indicator:checked, QTableView::indicator:checked {
    background-color: #6aa3d5;
    border-color: #6aa3d5;
}
QHeaderView::section {
    background-color: #404040;
    color: #e0e0e0;
    padding: 4px 6px;
    border: 1px solid #505050;
    font-weight: 500;
}
QPushButton {
    background-color: #3a3a3a;
    color: #e0e0e0;
    border: 1px solid #555;
    padding: 5px 14px;
    border-radius: 3px;
}
QPushButton:hover { background-color: #505a70; }
QPushButton:pressed { background-color: #4a5a75; }
QPushButton:default { border: 2px solid #6aa3d5; }
QPushButton:disabled { color: #7a7a7a; }
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QPlainTextEdit, QTextEdit {
    background-color: #353535;
    color: #e0e0e0;
    border: 1px solid #555;
    padding: 3px 5px;
    border-radius: 2px;
    selection-background-color: #4a5a75;
    selection-color: #ffffff;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #6aa3d5;
}
QGroupBox {
    border: 1px solid #555;
    border-radius: 4px;
    margin-top: 10px;
    padding-top: 8px;
    color: #e0e0e0;
    font-weight: 500;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: #9ab6d6;
}
QGroupBox::title:disabled { color: #7a7a7a; }
QTabWidget::pane { border: 1px solid #555; background: #2b2b2b; }
QTabBar::tab {
    background: #3a3a3a;
    color: #e0e0e0;
    padding: 5px 14px;
    border: 1px solid #555;
    border-bottom: none;
    border-top-left-radius: 3px;
    border-top-right-radius: 3px;
}
QTabBar::tab:selected { background: #2b2b2b; font-weight: 500; }
QTabBar::tab:disabled { color: #7a7a7a; }
QScrollBar:vertical { background: #2b2b2b; width: 12px; margin: 0; }
QScrollBar::handle:vertical { background: #555; border-radius: 6px; min-height: 20px; }
QScrollBar::handle:vertical:hover { background: #6a85b0; }
QScrollBar:horizontal { background: #2b2b2b; height: 12px; margin: 0; }
QScrollBar::handle:horizontal { background: #555; border-radius: 6px; min-width: 20px; }
QScrollBar::handle:horizontal:hover { background: #6a85b0; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QToolTip {
    background-color: #3a3a3a;
    color: #e0e0e0;
    border: 1px solid #a08030;
    padding: 4px;
}
"""

_ICONS = (Path(__file__).parent / "icons").as_posix()

#: spin-box buttons: (border, button, hover, pressed) per theme
_SPIN_COLORS = {
    "light": ("#b0b0b0", "#f3f3f3", "#d7e8ff", "#b9d7f7"),
    "dark": ("#555555", "#3f3f3f", "#505a70", "#4a5a75"),
}

SPIN_BUTTON_WIDTH = 18


def _spin_rules(theme: str) -> str:
    """Spin-box buttons and arrows drawn by the sheet (spec 029 RF-2).

    A sheet that styles a spin box's frame but not its buttons leaves them to
    the native style, which neither reserves their room (the arrows covered
    the number under ``windows11``) nor, under Fusion, draws the arrows.
    """

    border, button, hover, pressed = _SPIN_COLORS[theme]
    width = SPIN_BUTTON_WIDTH
    rules = f"""
QAbstractSpinBox {{ padding-right: {width + 2}px; }}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{
    subcontrol-origin: border;
    width: {width}px;
    border-left: 1px solid {border};
    background-color: {button};
}}
QAbstractSpinBox::up-button {{ subcontrol-position: top right; border-top-right-radius: 2px; }}
QAbstractSpinBox::down-button {{ subcontrol-position: bottom right; border-bottom-right-radius: 2px; }}
QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {{ background-color: {hover}; }}
QAbstractSpinBox::up-button:pressed, QAbstractSpinBox::down-button:pressed {{ background-color: {pressed}; }}
"""
    for arrow in ("up", "down"):
        rules += (
            f"QAbstractSpinBox::{arrow}-arrow {{ image: url({_ICONS}/spin_{arrow}_{theme}.svg); width: 8px; height: 5px; }}\n"
            f"QAbstractSpinBox::{arrow}-arrow:disabled, QAbstractSpinBox::{arrow}-arrow:off "
            f"{{ image: url({_ICONS}/spin_{arrow}_{theme}_disabled.svg); }}\n"
        )
    # spec 033 RF-8: the sidebar's fields (PanelSpinBox) have no arrows and keep no room for them
    rules += """
QAbstractSpinBox[compact="true"] { padding-right: 5px; }
QAbstractSpinBox[compact="true"]::up-button, QAbstractSpinBox[compact="true"]::down-button { width: 0px; border: none; }
QAbstractSpinBox[compact="true"]::up-arrow, QAbstractSpinBox[compact="true"]::down-arrow { image: none; width: 0px; }
"""
    return rules


#: folding sections of the sidebar: (title, rule under the header, hover, focus) per theme
_SECTION_COLORS = {
    "light": ("#40607a", "#c0c0c0", "#e8f1fb", "#4a90d9"),
    "dark": ("#9ab6d6", "#555555", "#3f4a5c", "#6aa3d5"),
}


def _section_rules(theme: str) -> str:
    """Headers of the sidebar's folding sections (spec 033): the title colour of the group boxes
    they replace, a rule under each, and a visible focus (U13). Checked means unfolded, not pressed.
    Also the square pick buttons of the fields (RF-12)."""

    title, rule, hover, focus = _SECTION_COLORS[theme]
    button_border, button = _SPIN_COLORS[theme][:2]  # spec 033 RF-12: the pick buttons look like the fields' buttons
    return f"""
QWidget#sectionHeader {{ border-bottom: 1px solid {rule}; margin-top: 4px; }}
QToolButton#sectionToggle, QToolButton#blockToggle {{
    color: {title}; background-color: transparent; border: 1px solid transparent; padding: 2px; margin: 0px;
}}
QToolButton#sectionToggle:checked, QToolButton#blockToggle:checked {{ background-color: transparent; border-color: transparent; }}
QToolButton#sectionToggle:hover, QToolButton#blockToggle:hover {{ background-color: {hover}; }}
QToolButton#sectionToggle:focus, QToolButton#blockToggle:focus {{ border: 1px solid {focus}; }}
QToolButton#pickButton {{ border: 1px solid {button_border}; background-color: {button}; padding: 1px; margin: 0px; }}
QToolButton#pickButton:hover {{ background-color: {hover}; }}
QToolButton#pickButton:focus {{ border: 1px solid {focus}; }}
"""


THEMES: dict[str, str] = {
    "light": _LIGHT + _spin_rules("light") + _section_rules("light"),
    "dark": _DARK + _spin_rules("dark") + _section_rules("dark"),
}

# Matplotlib series colors per theme (same family as the QSS tokens).
MPL_COLORS: dict[str, dict[str, str]] = {
    "light": {
        "figure": "#ffffff",
        "axes": "#202020",
        "grid": "#dedede",
        "envelope": "#4a90d9",
        "mc": "#40607a",
        "point": "#c0392b",
        "mogi": "#1e8449",
    },
    "dark": {
        "figure": "#2b2b2b",
        "axes": "#e0e0e0",
        "grid": "#555555",
        "envelope": "#6aa3d5",
        "mc": "#9ab6d6",
        "point": "#e67e22",
        "mogi": "#2ecc71",
    },
}


#: The palette the application had before any theme (restored by "light").
_ORIGINAL_PALETTE = None


def _dark_palette():
    """The dark theme's palette, from the colours its sheet already uses.

    Adapted from OGR-Slip2D ``ogr_gui/themes`` (v0.1.316, D301): same author
    and license.
    """

    from PySide6.QtGui import QColor, QPalette

    palette = QPalette()
    roles = {
        QPalette.ColorRole.Window: "#2b2b2b",
        QPalette.ColorRole.WindowText: "#e0e0e0",
        QPalette.ColorRole.Base: "#353535",
        QPalette.ColorRole.AlternateBase: "#3d3d3d",
        QPalette.ColorRole.Text: "#e0e0e0",
        QPalette.ColorRole.Button: "#3f3f3f",
        QPalette.ColorRole.ButtonText: "#e0e0e0",
        QPalette.ColorRole.BrightText: "#ffffff",
        QPalette.ColorRole.Highlight: "#4a5a75",
        QPalette.ColorRole.HighlightedText: "#ffffff",
        QPalette.ColorRole.ToolTipBase: "#1e1e1e",
        QPalette.ColorRole.ToolTipText: "#e0e0e0",
        QPalette.ColorRole.PlaceholderText: "#8a8a8a",
        QPalette.ColorRole.Link: "#8ab4f8",
        QPalette.ColorRole.Light: "#505050",
        QPalette.ColorRole.Midlight: "#454545",
        QPalette.ColorRole.Mid: "#3a3a3a",
        QPalette.ColorRole.Dark: "#202020",
        QPalette.ColorRole.Shadow: "#101010",
    }
    for role, color in roles.items():
        palette.setColor(role, QColor(color))
    for role in (QPalette.ColorRole.WindowText, QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor("#7a7a7a"))
    return palette


def apply_theme(app: QApplication, name: str) -> None:
    """Apply a named theme: the style sheet and, for dark, a dark palette.

    The sheet colours only the widgets it names; a plain panel (the sidebar
    inside its scroll area, spec 025a B2) keeps the palette's window colour,
    which stayed light under the dark sheet. The light theme puts back the
    palette the application had before any theme.
    """

    from PySide6.QtGui import QPalette

    global _ORIGINAL_PALETTE
    if _ORIGINAL_PALETTE is None:
        _ORIGINAL_PALETTE = QPalette(app.palette())
    app.setPalette(_dark_palette() if name == "dark" else QPalette(_ORIGINAL_PALETTE))
    app.setStyleSheet(THEMES[name])


def mpl_colors(name: str) -> dict[str, str]:
    return dict(MPL_COLORS[name])

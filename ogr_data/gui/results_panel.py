# SPDX-License-Identifier: AGPL-3.0-or-later
"""Results panel of the main window (specs 025b and 032).

Shows what the selected material computes, beside the graphs, so cause
(the parameters on the left) and effect stay in view together. Since spec
032 the results come in titled groups (Hoek-Brown classification,
Hoek-Brown criterion, Mohr-Coulomb fit, rock mass parameters): the core
says which groups and rows a material has (``core.result_groups``), the
window writes their texts and the panel only lays them out. It also echoes
the stress sampler.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from PySide6.QtCore import QCoreApplication, QEvent, QSize, Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QGroupBox, QLabel, QPushButton, QVBoxLayout, QWidget

from ..core.numbers import symbols
from ..core.result_groups import GROUP_KEYS, MC_FIT
from .forms import SidebarScroll
from .i18n import tr

_VALUE_STYLE = "font-family: Consolas, monospace;"
#: The panel is never narrower than this, and as wide as its content needs beyond it.
MIN_WIDTH = 220
#: Nested layouts between a row and the scroll area: rows, group, box, content, viewport.
_LAYOUT_LEVELS = 5


@dataclass
class PanelGroup:
    """A group as the panel shows it: texts already in the language and the display unit."""

    key: str
    title: str
    origin: str = ""
    rows: list[tuple[str, str, str]] = field(default_factory=list)  # (label, value, tooltip)


def two_lines(text: str) -> str:
    """``text`` broken at the space nearest its middle: a long button text stays whole in a narrow panel."""

    spaces = [i for i, ch in enumerate(text) if ch == " "]
    if not spaces:
        return text
    cut = min(spaces, key=lambda i: abs(i - len(text) / 2))
    return text[:cut] + "\n" + text[cut + 1:]


class _Section(QWidget):
    """One group: its title, the line saying where its values come from, and its rows."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        # compact on purpose: the four groups of a Hoek-Brown material must fit at 1366x768 (U1)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 4, 0, 0)
        self._layout.setSpacing(1)
        self.title = QLabel()
        font = self.title.font()
        font.setBold(True)
        self.title.setFont(font)
        self.title.setWordWrap(True)
        self._layout.addWidget(self.title)
        self.origin = QLabel()
        self.origin.setWordWrap(True)
        small = self.origin.font()
        small.setItalic(True)
        small.setPointSizeF(max(7.0, small.pointSizeF() - 1.0))  # a note, smaller than the values it explains
        self.origin.setFont(small)
        self._layout.addWidget(self.origin)
        self.rows_host = QWidget()
        self._grid = QGridLayout(self.rows_host)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setVerticalSpacing(2)
        self._grid.setColumnStretch(1, 1)
        self._layout.addWidget(self.rows_host)
        self._pairs: list[tuple[QLabel, QLabel]] = []

    def add_widget(self, widget: QWidget) -> None:
        """A control of the group, under its rows (the button of the fit)."""

        self._layout.addWidget(widget)

    def fill(self, title: str, origin: str, rows: list[tuple[str, str, str]]) -> None:
        self.title.setText(title)
        self.title.setVisible(bool(title))
        self.origin.setText(origin)
        self.origin.setVisible(bool(origin))
        # The label pairs are reused, not rebuilt: the panel is refilled at
        # every edit, and widgets waiting for deleteLater were still painted
        # under the new ones.
        while len(self._pairs) < len(rows):
            name = QLabel()
            shown = QLabel()
            shown.setWordWrap(True)  # a stress range wraps instead of widening the dock
            shown.setStyleSheet(_VALUE_STYLE)
            shown.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            shown.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            row = len(self._pairs)
            self._grid.addWidget(name, row, 0)
            self._grid.addWidget(shown, row, 1)
            self._pairs.append((name, shown))
        for index, (name, shown) in enumerate(self._pairs):
            used = index < len(rows)
            if used:
                label, value, tip = rows[index]
                name.setText(label)
                shown.setText(value)
                name.setToolTip(tip)  # spec 032 (U11): definition, unit, equation and source
                shown.setToolTip(tip)
            name.setVisible(used)
            shown.setVisible(used)

    def shown_rows(self) -> list[tuple[str, str]]:
        return [(name.text(), shown.text()) for name, shown in self._pairs if not name.isHidden()]

    def tooltips(self) -> list[str]:
        return [name.toolTip() for name, _ in self._pairs if not name.isHidden()]


class ResultsPanel(QWidget):
    def __init__(self, copy_action=None, fit_action=None, parent=None) -> None:
        super().__init__(parent)
        self._groups: list[PanelGroup] = []
        self._message = ""
        self._fit_action = fit_action

        # spec 032: the four groups fit at 1366x768; a lower window or the sampler
        # scroll the panel instead of forcing the window taller than the screen.
        # Sideways it never scrolls nor cuts: the area is as wide as its content
        # needs (the scroll area of the sidebar, spec 029).
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self._scroll = SidebarScroll()
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        outer.addWidget(self._scroll)
        content = QWidget()
        self._scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(6, 4, 6, 6)

        self._box = QGroupBox()
        box_layout = QVBoxLayout(self._box)
        box_layout.setContentsMargins(8, 6, 8, 8)
        box_layout.setSpacing(4)
        self._heading = QLabel()
        self._heading.setWordWrap(True)
        box_layout.addWidget(self._heading)
        self._sections: dict[str, _Section] = {}
        for key in GROUP_KEYS:  # fixed order (RF-1); the ones a material lacks are hidden
            section = _Section()
            section.setVisible(False)
            box_layout.addWidget(section)
            self._sections[key] = section
        # RF-11: the button of the fit, inside its group; it is the menu's action
        self.fit_button = QPushButton()
        self._sections[MC_FIT].add_widget(self.fit_button)
        if fit_action is not None:
            self.fit_button.clicked.connect(fit_action.trigger)
            fit_action.changed.connect(self._sync_fit_button)
            self._sync_fit_button()
        else:
            self.fit_button.setVisible(False)
        self._note = QLabel()
        self._note.setWordWrap(True)
        box_layout.addWidget(self._note)
        self.copy_button = QPushButton(tr("Copy material"))
        if copy_action is not None:
            self.copy_button.clicked.connect(copy_action)
        box_layout.addWidget(self.copy_button)
        layout.addWidget(self._box)

        # spec 025b RF-8: the sampler's reading, also in the status bar
        self._sampler_box = QGroupBox(tr("Sampler"))
        sampler_layout = QVBoxLayout(self._sampler_box)
        self._sampler = QLabel()
        self._sampler.setWordWrap(True)
        self._sampler.setStyleSheet(_VALUE_STYLE)
        self._sampler.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        sampler_layout.addWidget(self._sampler)
        self._sampler_box.setVisible(False)
        layout.addWidget(self._sampler_box)
        layout.addStretch(1)

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt)
        """At least MIN_WIDTH wide; wider when a row or a button needs it, so nothing is cut."""

        hint = super().minimumSizeHint()
        hint.setWidth(max(MIN_WIDTH, hint.width()))
        return hint

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt)
        """As wide as it must be and no more: the dock keeps its width from one material to the next."""

        hint = super().sizeHint()
        hint.setWidth(self.minimumSizeHint().width())
        return hint

    def _sync_fit_button(self) -> None:
        """The button follows its action: same text (on two lines), state and reason (RF-12)."""

        from .accelerators import plain

        action = self._fit_action
        self.fit_button.setText(two_lines(plain(action.text())))
        self.fit_button.setEnabled(action.isEnabled())
        self.fit_button.setToolTip(action.toolTip())
        self.fit_button.setAccessibleName(plain(action.text()))

    # ------------------------------------------------------------- results

    def set_groups(self, heading: str, groups: list[PanelGroup]) -> None:
        """Show the groups of a material under ``heading`` (spec 032 RF-1)."""

        self._groups = [
            PanelGroup(g.key, symbols(g.title), symbols(g.origin),
                       [(symbols(label), symbols(value), tip) for label, value, tip in g.rows])  # spec 025e
            for g in groups
        ]
        self._message = ""
        self._heading.setText(heading)
        by_key = {g.key: g for g in self._groups}
        for key, section in self._sections.items():
            group = by_key.get(key)
            if group is not None:
                section.fill(group.title, group.origin, group.rows)
            section.setVisible(group is not None)
        self._note.setText("")
        self._note.setVisible(False)
        self._content_changed()

    def set_message(self, heading: str, message: str) -> None:
        """No values to show: say why (a panel never stays silently empty)."""

        self._groups = []
        self._message = message
        self._heading.setText(heading)
        for section in self._sections.values():
            section.setVisible(False)
        self._note.setText(message)
        self._note.setVisible(bool(message))
        self._content_changed()

    def _content_changed(self) -> None:
        """Settle the layout now, and let the dock ask again for the width the content needs.

        A change of rows travels up one layout per pass of the event loop
        (rows, group, box, content, scroll area), and with word-wrapped
        labels each level depends on the one below: for a few frames a group
        was painted with its rows squeezed into the height it had before.
        The pending layout requests of the panel's widgets are served here,
        innermost first, in as many rounds as there are levels. The scroll
        area does not pass on a change of the content's width, so the panel
        does.
        """

        widgets = [*reversed(self.findChildren(QWidget)), self]  # children before their parents
        for _ in range(_LAYOUT_LEVELS):
            for widget in widgets:
                QCoreApplication.sendPostedEvents(widget, QEvent.Type.LayoutRequest)
        self._scroll.updateGeometry()
        self.updateGeometry()

    def rows(self) -> list[tuple[str, str]]:
        """Every (label, value) shown, group after group."""

        return [(label, value) for g in self._groups for label, value, _ in g.rows]

    def groups(self) -> list[tuple[str, list[tuple[str, str]]]]:
        """(title, rows) of the groups shown, in order."""

        return [(g.title, [(label, value) for label, value, _ in g.rows]) for g in self._groups]

    def origin(self, key: str) -> str:
        """The line under the title of group ``key`` ("" if it is not shown or has none)."""

        return next((g.origin for g in self._groups if g.key == key), "")

    def results_text(self) -> str:
        """The panel as plain text: each title and one ``label = value`` line per row, or the message."""

        if not self._groups:
            return self._message
        lines: list[str] = []
        for g in self._groups:
            if g.title:
                lines.append(g.title)
            lines += [f"{label} = {value}" for label, value, _ in g.rows]
        return "\n".join(lines)

    # ------------------------------------------------------------- sampler

    def set_sampler_text(self, text: str) -> None:
        """Show the sampler's reading; empty text hides the section."""

        self._sampler.setText(text.replace("   ", "\n"))
        self._sampler_box.setVisible(bool(text))

    def sampler_text(self) -> str:
        return self._sampler.text() if self._sampler_box.isVisibleTo(self) else ""

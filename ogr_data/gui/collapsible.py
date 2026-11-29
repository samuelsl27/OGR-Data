# SPDX-License-Identifier: AGPL-3.0-or-later
"""A section of the sidebar that folds (spec 033).

A header (a triangle, the title and, while folded, a one-line summary of
what the section holds) over a body. The header is a checkable tool
button, checked while unfolded: Tab reaches it, Space and Enter fold and
unfold it, and its accessible name says the state (RF-2, U13). A click
anywhere on the header row does the same.

Folding only hides the body: nothing is recomputed, nothing goes to the
undo history or the project (RF-7). The section asks for the same widths
folded or not, so the sidebar does not jump when a section unfolds (spec
029 RF-5); folded, it is only as tall as its header.

The triangles are drawn for this repository (``icons/section_*.svg``),
one per theme; the title stays plain translated text (no ▸ character
mixed into it, which without the right font shows as a box).

A folded section with a field to correct says so in its header, with the
style's warning icon and how many (RF-6): it counts the error notes of
its body (those of specs 030 and 031, registered with
:meth:`CollapsibleSection.register_notes`) that are shown, and does not
unfold by itself.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEvent, QSize, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QSizePolicy, QStyle, QToolButton, QVBoxLayout,
                               QWidget)

from .i18n import tr

_ICONS = Path(__file__).parent / "icons"


def section_icon(expanded: bool, theme: str) -> QIcon:
    """The triangle of a header: down while unfolded, right while folded."""

    name = "expanded" if expanded else "collapsed"
    return QIcon(str(_ICONS / f"section_{name}_{theme if theme == 'dark' else 'light'}.svg"))


class _Toggle(QToolButton):
    """The header's button: Space folds it (as any button), and Enter too (RF-2)."""

    def keyPressEvent(self, event) -> None:  # noqa: N802 (Qt)
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.click()
            event.accept()
            return
        super().keyPressEvent(event)


class ElidedLabel(QLabel):
    """One line cut with "…" to the width it gets; it never asks for more than a little.

    A summary holds the material's name: at its full width a long name
    would widen the sidebar (spec 029 RF-5).
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._full = ""
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    def set_full_text(self, text: str) -> None:
        self._full = text
        self._elide()

    def full_text(self) -> str:
        return self._full

    def _elide(self) -> None:
        width = max(0, self.contentsRect().width())
        super().setText(self.fontMetrics().elidedText(self._full, Qt.TextElideMode.ElideRight, width))

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt)
        super().resizeEvent(event)
        self._elide()

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt)
        return QSize(0, super().minimumSizeHint().height())

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt)
        return QSize(0, super().sizeHint().height())


class _ShrinkLabel(QLabel):
    """Its whole text when there is room; it may shrink to nothing rather than widen the section."""

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt)
        return QSize(0, super().minimumSizeHint().height())


class _HeaderRow(QWidget):
    """The row of the header: a click outside the button (on the summary) folds too."""

    clicked = Signal()

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt)
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt)
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)


class CollapsibleSection(QWidget):
    """A titled section of the sidebar that folds (spec 033 RF-1 to RF-3).

    ``key`` names it in the settings and the menu; ``level`` 1 is a block
    inside a section (the Residual block, RF-17), with a lighter header.
    """

    toggled = Signal(bool)  # True: unfolded

    def __init__(self, key: str, title: str, level: int = 0, parent=None) -> None:
        super().__init__(parent)
        self.key = key
        self._title = title
        self._summary = ""
        self._theme = "light"
        self._body: QWidget | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self._header = _HeaderRow()
        self._header.setObjectName("sectionHeader" if level == 0 else "blockHeader")
        self._header.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        header = QHBoxLayout(self._header)
        header.setContentsMargins(0, 0, 4, 0)
        header.setSpacing(0)  # the summary keeps its gap inside: shown or not, the same widths
        self.toggle = _Toggle()
        self.toggle.setObjectName("sectionToggle" if level == 0 else "blockToggle")
        self.toggle.setCheckable(True)
        self.toggle.setChecked(True)
        self.toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.toggle.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.toggle.setIconSize(QSize(12, 12))
        if level == 0:
            font = self.toggle.font()
            font.setBold(True)
            self.toggle.setFont(font)
        header.addWidget(self.toggle, 0, Qt.AlignmentFlag.AlignLeft)  # the title at the left, as a group box's
        # RF-6: the fields to correct of a folded section
        self.notice_icon = QLabel()
        self.notice_icon.setContentsMargins(6, 0, 0, 0)
        self.notice_icon.setVisible(False)
        header.addWidget(self.notice_icon)
        self.notice_label = _ShrinkLabel()
        self.notice_label.setObjectName("sectionNotice")
        self.notice_label.setContentsMargins(3, 0, 0, 0)
        self.notice_label.setVisible(False)
        header.addWidget(self.notice_label)
        self._notes: list[QLabel] = []
        self._problems = 0
        self.summary_label = ElidedLabel()
        self.summary_label.setObjectName("sectionSummary")
        self.summary_label.setContentsMargins(6, 0, 0, 0)
        header.addWidget(self.summary_label, stretch=1)
        layout.addWidget(self._header)
        self._container = QWidget()
        self._body_layout = QVBoxLayout(self._container)
        self._body_layout.setContentsMargins(0 if level == 0 else 8, 0, 0, 4)
        layout.addWidget(self._container)

        self.toggle.toggled.connect(self._on_toggled)
        self._header.clicked.connect(self.toggle.click)
        self._refresh()

    # ------------------------------------------------------------- content

    def set_body(self, widget: QWidget) -> None:
        """The widget the section folds."""

        self._body = widget
        self._body_layout.addWidget(widget)

    def body(self) -> QWidget | None:
        return self._body

    def title(self) -> str:
        return self._title

    def setTitle(self, title: str) -> None:  # noqa: N802 (as QGroupBox, which it replaces)
        self._title = title
        self._refresh()

    def set_summary(self, text: str) -> None:
        """The one line said while folded (RF-3)."""

        self._summary = text
        self._refresh()

    def summary(self) -> str:
        return self._summary

    def register_notes(self, notes) -> None:
        """The error notes of the body (RF-6): shown, each is a field to correct."""

        for note in notes:
            if note not in self._notes:
                self._notes.append(note)
                note.installEventFilter(self)
        self._refresh()

    def clear_notes(self) -> None:
        """Forget the registered notes (the form that held them is being rebuilt)."""

        for note in self._notes:
            try:
                note.removeEventFilter(self)
            except RuntimeError:  # already deleted with its form
                pass
        self._notes = []
        self._refresh()

    def problems(self) -> int:
        """How many registered notes are shown (whether the section is folded or not)."""

        count = 0
        for note in self._notes:
            try:
                count += bool(not note.isHidden() and note.text())
            except RuntimeError:  # deleted with a rebuilt form before clear_notes
                pass
        return count

    def eventFilter(self, watched, event) -> bool:  # noqa: N802 (Qt)
        if event.type() in (QEvent.Type.ShowToParent, QEvent.Type.HideToParent) and watched in self._notes:
            self._refresh()
        return False

    # --------------------------------------------------------------- state

    def is_expanded(self) -> bool:
        return self.toggle.isChecked()

    def set_expanded(self, expanded: bool) -> None:
        self.toggle.setChecked(expanded)

    def _on_toggled(self, expanded: bool) -> None:
        focus = QApplication.focusWidget()
        if not expanded and focus is not None and self._container.isAncestorOf(focus):
            self.toggle.setFocus()  # the focus does not stay in a hidden field
        self._container.setVisible(expanded)
        self._refresh()
        self.updateGeometry()
        self.toggled.emit(expanded)

    def apply_theme(self, theme: str) -> None:
        self._theme = theme
        self._refresh()

    def _refresh(self) -> None:
        expanded = self.is_expanded()
        self.toggle.setText(self._title)
        self.toggle.setIcon(section_icon(expanded, self._theme))
        self.summary_label.set_full_text(self._summary)
        self.summary_label.setVisible(not expanded and bool(self._summary))
        state = tr("expanded") if expanded else tr("collapsed")
        self.toggle.setAccessibleName(f"{self._title}, {state}")
        problems = self.problems()
        notice = ""
        if problems:
            notice = tr("1 value to correct") if problems == 1 else tr("{0} values to correct").format(problems)
            self.notice_icon.setPixmap(self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxWarning).pixmap(14, 14))
        self.notice_label.setText(notice)
        self.notice_icon.setVisible(not expanded and bool(notice))
        self.notice_label.setVisible(not expanded and bool(notice))
        said = " · ".join(text for text in (notice, self._summary) if text)
        self.toggle.setAccessibleDescription(said)
        self.toggle.setToolTip(f"{self._title}: {said}" if said else self._title)

    # --------------------------------------------------------------- sizes

    def _width(self, toggle: QSize, body: QSize | None) -> int:
        """The header's button or the body, whichever is wider, folded or not (spec 029 RF-5).

        The summary and the notice take what is left and never widen it.
        """

        head = self._header.layout().contentsMargins()
        width = toggle.width() + head.left() + head.right()
        if body is not None:
            margins = self._body_layout.contentsMargins()
            width = max(width, body.width() + margins.left() + margins.right())
        return width

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt)
        hint = super().minimumSizeHint()
        hint.setWidth(self._width(self.toggle.minimumSizeHint(), self._body.minimumSizeHint() if self._body else None))
        return hint

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt)
        hint = super().sizeHint()
        hint.setWidth(self._width(self.toggle.sizeHint(), self._body.sizeHint() if self._body else None))
        return hint

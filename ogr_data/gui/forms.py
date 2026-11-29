# SPDX-License-Identifier: AGPL-3.0-or-later
"""Layout pieces of the sidebar that follows its splitter (specs 029 and 033)."""

from __future__ import annotations

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtWidgets import QFormLayout, QLayout, QScrollArea


def responsive_form(form: QFormLayout) -> QFormLayout:
    """Fields take the width there is; a row that does not fit puts its label above (spec 029 RF-3, RF-4).

    Cutting the label or squeezing the field below its minimum is what made
    «Ángulo de rozamiento de pic» and «0,01(» (UX review, 2026-11-28).
    """

    form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
    form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
    return form


class SidebarScroll(QScrollArea):
    """Vertical scroll area as wide as its content needs, never scrolled sideways (spec 029 RF-4, RF-5).

    A plain ``QScrollArea`` lets the splitter shrink it to nothing and then
    shows a horizontal bar; this one tells the splitter the content's own
    minimum and preferred widths, plus the vertical bar's.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    def _chrome(self) -> int:
        return 2 * self.frameWidth() + self.verticalScrollBar().sizeHint().width()

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt)
        hint = super().minimumSizeHint()
        if self.widget() is not None:
            hint.setWidth(self.widget().minimumSizeHint().width() + self._chrome())
        return hint

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt)
        hint = super().sizeHint()
        if self.widget() is not None:
            hint.setWidth(self.widget().sizeHint().width() + self._chrome())
        return hint


class WrapRow(QLayout):
    """Items in one row while they fit at their preferred width; otherwise all in a column (spec 033).

    RF-13 and RF-15 ask for "one below the other" when the row does not fit
    whole, not for a flow that leaves two items above and one below. The
    minimum width is that of the widest item, so a row never raises the
    sidebar's minimum (spec 029 RF-5); the height follows the width
    (``heightForWidth``), as a wrapped form row does.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._items = []  # kept here: Qt owns the items, Python must keep them referenced
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(6)

    # --------------------------------------------------- QLayout interface

    def addItem(self, item) -> None:  # noqa: N802 (Qt)
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int):  # noqa: N802 (Qt)
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index: int):  # noqa: N802 (Qt)
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self) -> Qt.Orientation:  # noqa: N802 (Qt)
        return Qt.Orientation.Horizontal

    def hasHeightForWidth(self) -> bool:  # noqa: N802 (Qt)
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802 (Qt)
        return self._arrange(QRect(0, 0, width, 0), move=False)

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt)
        items = self._shown()
        margins = self.contentsMargins()
        width = sum(i.sizeHint().width() for i in items) + self.spacing() * max(0, len(items) - 1)
        height = max((i.sizeHint().height() for i in items), default=0)
        return QSize(width + margins.left() + margins.right(), height + margins.top() + margins.bottom())

    def minimumSize(self) -> QSize:  # noqa: N802 (Qt)
        items = self._shown()
        margins = self.contentsMargins()
        width = max((i.minimumSize().width() for i in items), default=0)
        return QSize(width + margins.left() + margins.right(), self.heightForWidth(width + margins.left() + margins.right()))

    def setGeometry(self, rect: QRect) -> None:  # noqa: N802 (Qt)
        super().setGeometry(rect)
        self._arrange(rect, move=True)

    # ------------------------------------------------------------ layout

    def _shown(self) -> list:
        return [i for i in self._items if not i.isEmpty()]

    def fits(self, width: int) -> bool:
        """True when the items go in one row at ``width``."""

        return self.sizeHint().width() <= width

    def _arrange(self, rect: QRect, move: bool) -> int:
        """Place the items in ``rect`` (when ``move``); the height they take."""

        items = self._shown()
        margins = self.contentsMargins()
        inner = rect.adjusted(margins.left(), margins.top(), -margins.right(), -margins.bottom())
        spacing = self.spacing()
        if not items:
            return 0
        if self.fits(rect.width()):
            # one row: each item its preferred width, the extra shared out evenly
            widths = [i.sizeHint().width() for i in items]
            extra = inner.width() - sum(widths) - spacing * (len(items) - 1)
            share, rest = divmod(max(0, extra), len(items))
            height = max(i.sizeHint().height() for i in items)
            x = inner.x()
            for index, (item, width) in enumerate(zip(items, widths)):
                width += share + (1 if index < rest else 0)
                if move:
                    item.setGeometry(QRect(x, inner.y(), width, height))
                x += width + spacing
            return height + margins.top() + margins.bottom()
        # one column: each item the whole width
        y = inner.y()
        for item in items:
            height = item.heightForWidth(inner.width()) if item.hasHeightForWidth() else item.sizeHint().height()
            if move:
                item.setGeometry(QRect(inner.x(), y, inner.width(), height))
            y += height + spacing
        return y - spacing - inner.y() + margins.top() + margins.bottom()

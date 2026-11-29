# SPDX-License-Identifier: AGPL-3.0-or-later
"""Numeric field that shows numbers as the reference program does (spec 025e).

A ``QDoubleSpinBox`` pads every value to its fixed decimals
(``10.500000 kPa``) and rounds what is typed to them. This one shows the
value with :func:`ogr_data.core.numbers.format_number` (up to 6
significant figures, no padding; angles with 4 decimals) in the decimal
separator of the language. Underneath it keeps every digit of the value
typed (spec 030): Qt rounds a spin box's value to its decimals, and with
the 10 of before an s of a very poor rock mass (~1e-7) lost its digits.
"""

from __future__ import annotations

import re

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QValidator
from PySide6.QtWidgets import QAbstractSpinBox, QDoubleSpinBox, QStyle, QStyleOptionSpinBox

from ..core.numbers import format_number
from .i18n import localize, parse_number

#: a number as typed: "," or "." as decimal separator, optional exponent (spec 030)
_NUMBER = re.compile(r"[+-]?(\d+([.,]\d*)?|[.,]\d+)([eE][+-]?\d+)?")
#: what can still become one while typing ("", "-", "1e", "1,5e-")
_PARTIAL = re.compile(r"[+-]?(\d*([.,]\d*)?)([eE][+-]?)?")

#: the most decimals Qt allows (DBL_MAX_10_EXP + DBL_DIG): no double is rounded (spec 030 RF-1)
PRECISION = 323

#: spec 029 RF-1: the longest text format_number gives (6 significant
#: figures in scientific notation, negative); the field is sized for it,
#: not for its range, which with 10 decimals asked for far more than it shows
_WIDEST = -1.23457e8


class NumberSpinBox(QDoubleSpinBox):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        super().setDecimals(PRECISION)

    def setDecimals(self, _decimals: int) -> None:  # noqa: N802 (Qt)
        """Ignored: the display is by significant figures and the value keeps full precision."""

        super().setDecimals(PRECISION)

    def _bare(self, text: str) -> str:
        text = text.strip()
        for affix in (self.prefix().strip(), self.suffix().strip()):
            if affix and affix in text:
                text = text.replace(affix, "")
        return text.strip()

    def validate(self, text: str, pos: int):  # noqa: N802 (Qt)
        """Accept what the display writes (exponents included) and any decimal separator (spec 030).

        Qt's own check stops at the exponent of a value shown as "3.05902e-07".
        """

        bare = self._bare(text)
        if _NUMBER.fullmatch(bare):
            value = parse_number(bare)
            state = QValidator.State.Acceptable if self.minimum() <= value <= self.maximum() else QValidator.State.Intermediate
        elif _PARTIAL.fullmatch(bare):
            state = QValidator.State.Intermediate
        else:
            state = QValidator.State.Invalid
        return state, text, pos

    def valueFromText(self, text: str) -> float:  # noqa: N802 (Qt)
        """The number typed, every digit of it (spec 030 RF-1)."""

        try:
            return parse_number(self._bare(text))
        except ValueError:
            return self.value()

    def textFromValue(self, value: float) -> str:  # noqa: N802 (Qt)
        kind = "angle" if self.suffix().strip() in ("°", "deg") else "general"
        return localize(format_number(value, kind))

    def sizeHint(self) -> QSize:  # noqa: N802 (Qt)
        """As ``QAbstractSpinBox::sizeHint``, measured on the widest text shown (spec 029 RF-1)."""

        fm = self.fontMetrics()
        texts = (localize(format_number(_WIDEST)), self.lineEdit().text())
        fixed = self.prefix() + self.suffix() + " "
        width = max(fm.horizontalAdvance(fixed + text) for text in texts) + 2  # + cursor
        option = QStyleOptionSpinBox()
        self.initStyleOption(option)
        self._size_option(option)
        contents = QSize(width, self.lineEdit().sizeHint().height())
        return self.style().sizeFromContents(QStyle.ContentsType.CT_SpinBox, option, contents, self)

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (Qt)
        return self.sizeHint()

    def _size_option(self, option: QStyleOptionSpinBox) -> None:
        """How the style is asked for the size; a field with arrows, as drawn."""


class PanelSpinBox(NumberSpinBox):
    """A field of the sidebar: no arrows, and the wheel only while it has the focus (spec 033).

    The values of the sidebar are always typed (RF-8); Up and Down still
    step them (RF-10). The arrows go through the theme's sheet: the
    ``compact`` property gives them no width. ``NoButtons`` is not used
    because under any style sheet Qt 6.12 then lays the edit field out
    1 px wide (measured on 2026-11-29 under Fusion and windows11).

    Without the focus a turn of the wheel scrolls the sidebar instead of
    changing the number under the pointer (RF-11); with it, it steps as in
    any field.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setProperty("compact", True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)  # not WheelFocus: the wheel does not take it

    def _size_option(self, option: QStyleOptionSpinBox) -> None:
        """Measured as a field without arrows: windows11 otherwise still counts their room (~40 px)."""

        option.buttonSymbols = QAbstractSpinBox.ButtonSymbols.NoButtons
        option.subControls = QStyle.SubControl.SC_SpinBoxFrame | QStyle.SubControl.SC_SpinBoxEditField

    def wheelEvent(self, event) -> None:  # noqa: N802 (Qt)
        if not self.hasFocus():
            event.ignore()  # on to the scroll area
            return
        super().wheelEvent(event)

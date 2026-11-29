# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spec 033: a compact sidebar (collapsible sections, fields without arrows, regrouped inputs).

No new formula (rule 1 does not apply, as the spec says): the guarantee is
that the results do not move. The blocks of parameters and their
summaries are defined in the core (``core.parameter_blocks``) and the
window asks it.
"""

from __future__ import annotations


# ------------------------------------------------------------- T3: blocks


def test_every_field_in_one_block() -> None:
    """RF-14, RF-16: every field of the registry in one block and only one, none invented."""

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA

    for key, crit in CRITERIA.items():
        placed = [f for block in pb.blocks(key) for f in block.fields]
        registry = [f.key for f in crit.fields]
        assert sorted(placed) == sorted(registry), (key, set(placed) ^ set(registry))
        assert len(placed) == len(set(placed)), (key, placed)
        for block in pb.blocks(key):
            assert block.fields, (key, block.key)
            assert block.title == pb.TITLES[block.key]


def test_blocks_at_most_nine() -> None:
    """RF-16: no block over 9 fields (U2: 7 ± 2)."""

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA

    assert pb.MAX_FIELDS == 9
    for key in CRITERIA:
        for block in pb.blocks(key):
            assert len(block.fields) <= pb.MAX_FIELDS, (key, block.key, len(block.fields))


def test_blocks_by_criterion() -> None:
    """RF-14, RF-16: titles, order and fields of the plan's table."""

    from ogr_data.core import parameter_blocks as pb

    def layout(criterion):
        return [(b.title, list(b.fields)) for b in pb.blocks(criterion)]

    assert layout("generalized_hoek_brown") == [
        ("Classification", ["define_by", "sigci", "gsi", "mi", "d"]),
        ("Criterion constants", ["mb", "s", "a"]),
        ("Deformability", ["ei", "modulus_method", "erm"]),
        ("Tensile", ["tensile_cutoff_type"]),
        ("Residual", ["set_residual_to_peak", "gsi_residual", "mi_residual", "d_residual",
                      "mb_residual", "s_residual", "a_residual"]),
    ]
    assert layout("mohr_coulomb") == [
        ("Peak", ["peak_cohesion", "peak_friction"]),
        ("Tensile", ["peak_tensile"]),
        ("Residual", ["set_residual_to_peak", "residual_tensile", "residual_cohesion", "residual_friction"]),
        ("Other", ["material_type", "dilation"]),
    ]
    for cam in ("cam_clay", "modified_cam_clay"):
        assert layout(cam) == [
            ("Critical state", ["critical_state_slope", "volume_reference", "specific_volume_unit_pressure",
                                "kappa", "lambda"]),
            ("Initial state", ["initial_consolidation", "ocr", "preconsolidation_stress"]),
        ], cam
    assert layout("norsand") == [
        ("Critical state", ["m_tc", "lambda", "gamma"]),
        ("Plasticity", ["h0", "chi_tc", "n", "hy"]),
        ("Initial state", ["psi0", "initial_consolidation_condition", "ocr"]),
        ("Other", ["cap_softening", "fluid_bulk_modulus"]),
    ]
    assert layout("softening_hardening") == [
        ("Peak", ["peak_friction", "peak_cohesion"]),
        ("Tensile", ["peak_tensile"]),
        ("Cone", ["cone_hardening_type", "hardening_property", "cone_hardening_table", "dilation_angle",
                  "cone_dilation_type"]),
        ("Cap", ["cap_type", "cap_hardening_type", "initial_mean_stress", "lambda_kappa", "cap_hardening_table"]),
    ]
    # the residual block is the one that folds (RF-17): the same key in every criterion that has one
    assert [b.key for b in pb.blocks("power_curve")] == ["peak", "residual", "other"]
    assert [b.key for b in pb.blocks("barton_bandis")] == ["peak", "residual"]
    assert pb.RESIDUAL == "residual"


# ------------------------------------------------------------- T4: summaries and symbols


def test_summary_fields() -> None:
    """RF-3 (as changed on 2026-11-29): the main data of each criterion, by "Define by" in GHB."""

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA, defaults

    ghb = defaults("generalized_hoek_brown")
    assert pb.summary_fields("generalized_hoek_brown", ghb) == ("sigci", "gsi", "mi", "d")
    direct = dict(ghb, define_by="mb, s, a")
    assert pb.summary_fields("generalized_hoek_brown", direct) == ("sigci", "mb", "s", "a")
    assert pb.summary_fields("mohr_coulomb", defaults("mohr_coulomb")) == ("peak_cohesion", "peak_friction")
    for key in CRITERIA:
        fields = pb.summary_fields(key, defaults(key))
        assert 1 <= len(fields) <= 4, key
        numeric = {f.key for f in CRITERIA[key].fields if f.kind == "float"}
        assert set(fields) <= numeric, (key, fields)


def test_residual_summary() -> None:
    """RF-17: "same as peak" while Set Residual to Peak is ticked, else the residual values."""

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA, defaults

    for key in ("mohr_coulomb", "hoek_brown", "drucker_prager", "generalized_hoek_brown"):
        params = defaults(key)
        assert pb.residual_summary_fields(key, dict(params, set_residual_to_peak=True)) is None, key
        fields = pb.residual_summary_fields(key, dict(params, set_residual_to_peak=False))
        assert fields and all(f in pb.blocks_by_key(key)[pb.RESIDUAL].fields for f in fields), (key, fields)
    ghb = dict(defaults("generalized_hoek_brown"), set_residual_to_peak=False)
    assert pb.residual_summary_fields("generalized_hoek_brown", ghb) == ("gsi_residual", "mi_residual", "d_residual")
    direct = dict(ghb, define_by="mb, s, a")
    assert pb.residual_summary_fields("generalized_hoek_brown", direct) == ("mb_residual", "s_residual", "a_residual")
    # no "Set Residual to Peak": always its values
    assert pb.residual_summary_fields("power_curve", defaults("power_curve")) == (
        "residual_a", "residual_b", "residual_c", "residual_d")
    # a criterion without a residual block has no residual summary
    for key in CRITERIA:
        if pb.RESIDUAL not in pb.blocks_by_key(key):
            assert pb.residual_summary_fields(key, defaults(key)) is None, key


def test_symbols_for_summaries_and_picks() -> None:
    """RF-3, RF-12: a short symbol for every summary field and every field with a table, no internal key."""

    import re

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA, defaults
    from ogr_data.core.numbers import symbols

    assert pb.symbol("generalized_hoek_brown", "sigci") == "σci"
    assert pb.symbol("mohr_coulomb", "peak_friction") == "φ"
    assert pb.symbol("barton_bandis", "phi_r") == "φr"
    for key, crit in CRITERIA.items():
        params = defaults(key)
        wanted = set(pb.summary_fields(key, params)) | {f.key for f in crit.fields if f.pick}
        for mode in (True, False):
            wanted |= set(pb.residual_summary_fields(key, dict(params, set_residual_to_peak=mode)) or ())
        if key == "generalized_hoek_brown":
            direct = dict(params, define_by="mb, s, a", set_residual_to_peak=False)
            wanted |= set(pb.summary_fields(key, direct)) | set(pb.residual_summary_fields(key, direct))
        for field in wanted:
            text = symbols(pb.symbol(key, field))
            assert text and len(text) <= 4, (key, field, text)
            assert "_" not in text and not re.search(r"sig|phi|psi", text), (key, field, text)


# ------------------------------------------------------------- T5: fields without arrows

from contextlib import contextmanager


def _app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def _styles() -> list[str]:
    from PySide6.QtWidgets import QStyleFactory

    keys = {k.lower(): k for k in QStyleFactory.keys()}
    return [keys[k] for k in ("fusion", "windows11") if k in keys]


@contextmanager
def _styled(style: str, theme: str):
    """The application under ``style`` and ``theme``; both restored after (rule 5)."""

    from ogr_data.gui.themes import apply_theme

    app = _app()
    old_style, old_sheet = app.style().name(), app.styleSheet()
    app.setStyle(style)
    apply_theme(app, theme)
    try:
        yield app
    finally:
        app.setStyle(old_style)
        app.setStyleSheet(old_sheet)


def _spin_buttons(spin):
    from PySide6.QtWidgets import QStyle, QStyleOptionSpinBox

    option = QStyleOptionSpinBox()
    spin.initStyleOption(option)
    style = spin.style()
    return [style.subControlRect(QStyle.ComplexControl.CC_SpinBox, option, control, spin)
            for control in (QStyle.SubControl.SC_SpinBoxUp, QStyle.SubControl.SC_SpinBoxDown)]


def _host(*widgets, width: int = 300):
    from PySide6.QtWidgets import QVBoxLayout, QWidget

    host = QWidget()
    layout = QVBoxLayout(host)
    for widget in widgets:
        layout.addWidget(widget)
    host.resize(width, 40 * len(widgets) + 20)
    host.show()
    for _ in range(3):
        _app().processEvents()
    return host


def test_panel_spin_has_no_arrows() -> None:
    """RF-8, RF-9: no arrow to click and the text takes the field; a dialog's field keeps its arrows."""

    from ogr_data.gui.number_spin import NumberSpinBox, PanelSpinBox

    for style in _styles():
        for theme in ("light", "dark"):
            with _styled(style, theme) as app:
                panel, dialog = PanelSpinBox(), NumberSpinBox()
                panel.setRange(-1e9, 1e12)
                panel.setValue(-1.23457e8)
                dialog.setValue(12.5)
                host = _host(panel, dialog)
                try:
                    tag = f"{style}/{theme}"
                    assert all(rect.width() <= 0 for rect in _spin_buttons(panel)), (tag, _spin_buttons(panel))
                    assert all(rect.width() >= 18 for rect in _spin_buttons(dialog)), (tag, _spin_buttons(dialog))
                    edit = panel.lineEdit()
                    # the edit field reaches the right border: no room kept for arrows
                    assert edit.geometry().right() >= panel.width() - 4, (tag, edit.geometry(), panel.width())
                    assert dialog.lineEdit().geometry().right() < dialog.width() - 18, tag
                    # its own width is that of the widest number, less the arrows' room
                    assert panel.sizeHint().width() < dialog.sizeHint().width() - 15, (tag, panel.sizeHint(), dialog.sizeHint())
                    text = edit.text()
                    panel.resize(panel.sizeHint())
                    app.processEvents()
                    assert edit.width() >= edit.fontMetrics().horizontalAdvance(text) + 4, (tag, text, edit.width())
                finally:
                    host.close()
                    host.deleteLater()
                    app.processEvents()


def test_panel_spin_keys_step() -> None:
    """RF-10: Up and Down still change the value."""

    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from ogr_data.gui.number_spin import PanelSpinBox

    app = _app()
    spin = PanelSpinBox()
    spin.setRange(0.0, 100.0)
    spin.setSingleStep(0.5)
    spin.setValue(10.0)
    host = _host(spin)
    try:
        spin.setFocus()
        QTest.keyClick(spin, Qt.Key.Key_Up)
        assert spin.value() == 10.5
        QTest.keyClick(spin, Qt.Key.Key_Down)
        QTest.keyClick(spin, Qt.Key.Key_Down)
        assert spin.value() == 9.5
    finally:
        host.close()
        host.deleteLater()
        app.processEvents()


def _wheel(widget, steps: int = -1):
    """Send a wheel turn to ``widget``; the event comes back to say whether it was taken.

    A wheel event sent by code is not passed on to the parents when ignored
    (Qt propagates only the ones that come from the system): a test sees
    the field ignore it and the scroll area take it, separately.
    """

    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent

    centre = QPointF(widget.rect().center())
    event = QWheelEvent(centre, QPointF(widget.mapToGlobal(QPoint(int(centre.x()), int(centre.y())))), QPoint(0, 0),
                        QPoint(0, 120 * steps), Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                        Qt.ScrollPhase.NoScrollPhase, False)
    _app().sendEvent(widget, event)
    return event


def test_panel_spin_wheel_needs_focus() -> None:
    """RF-11: without the focus the wheel leaves the value alone (and goes on to the parent); with it, steps."""

    from PySide6.QtCore import Qt

    from ogr_data.gui.number_spin import PanelSpinBox

    app = _app()
    spin, other = PanelSpinBox(), PanelSpinBox()
    for s in (spin, other):
        s.setRange(0.0, 100.0)
        s.setValue(10.0)
    host = _host(spin, other)
    try:
        assert spin.focusPolicy() == Qt.FocusPolicy.StrongFocus
        other.setFocus()
        app.processEvents()
        _wheel(spin, -1)
        assert spin.value() == 10.0
        spin.setFocus()
        app.processEvents()
        _wheel(spin, -1)
        assert spin.value() == 9.0
    finally:
        host.close()
        host.deleteLater()
        app.processEvents()


# ------------------------------------------------------------- T6: the window's fields


@contextmanager
def _window(language: str = "en", size: tuple[int, int] = (1366, 768), style: str | None = None):
    """A main window shown at ``size``; language, style and theme restored after (rule 5)."""

    from ogr_data.gui import i18n
    from ogr_data.gui.main_window import MainWindow

    app = _app()
    old_style, old_language = app.style().name(), i18n.current_language()
    if style:
        app.setStyle(style)
    i18n.set_language(language)
    w = MainWindow()
    w.ask_unsaved = lambda: "discard"
    try:
        w.resize(*size)
        w.show()
        for _ in range(3):
            app.processEvents()
        yield w, app
    finally:
        w._set_theme("light")
        w.close()
        w.deleteLater()
        app.processEvents()
        i18n.set_language(old_language)
        app.setStyle(old_style)


def _sidebar(w):
    from PySide6.QtWidgets import QScrollArea

    return w.findChild(QScrollArea, "sidebar")


def _choose(combo, data) -> None:
    combo.setCurrentIndex(combo.findData(data))


def test_sidebar_numbers_without_arrows() -> None:
    """RF-8: every numeric field of the sidebar, in the ten criteria, without arrows."""

    from PySide6.QtWidgets import QAbstractSpinBox

    from ogr_data.core.models import CRITERIA
    from ogr_data.gui.number_spin import PanelSpinBox

    with _window() as (w, app):
        inner = _sidebar(w).widget()
        for criterion in CRITERIA:
            _choose(w._criterion_combo, criterion)
            app.processEvents()
            spins = inner.findChildren(QAbstractSpinBox)
            assert spins, criterion
            for spin in spins:
                assert isinstance(spin, PanelSpinBox), (criterion, type(spin).__name__)
                if spin.isVisibleTo(inner):
                    assert all(rect.width() <= 0 for rect in _spin_buttons(spin)), (criterion, spin.toolTip()[:40])
        for key in ("sig3max", "unit_weight", "app_depth"):
            assert isinstance(getattr(w, f"_{key}"), PanelSpinBox), key


def test_dialogs_keep_arrows() -> None:
    """RF-9: the dialogs' numeric fields keep their arrows (spec 029 RF-2)."""

    from PySide6.QtWidgets import QAbstractSpinBox

    from ogr_data.gui.calibration_dialog import CalibrationDialog
    from ogr_data.gui.estimation import JrcDialog, ModulusRatioDialog
    from ogr_data.gui.fit_dialog import FitDialog
    from ogr_data.gui.number_spin import PanelSpinBox
    from ogr_data.gui.soil_classifier import SoilClassifierDialog

    with _window() as (w, app):
        dialogs = {
            "fit": FitDialog(w),  # its fixed values exist for Generalized Hoek-Brown (chosen below)
            "calibration": CalibrationDialog(w, w._project, w._current, "kPa"),
            "modulus ratio": ModulusRatioDialog(50000.0, "kPa", w),
            "jrc": JrcDialog(10.0, w),
            "classifier": SoilClassifierDialog(w),
        }
        try:
            fit = dialogs["fit"]
            fit._criterion.setCurrentIndex(fit._criterion.findData("generalized_hoek_brown"))
            for name, dialog in dialogs.items():
                dialog.show()
                app.processEvents()
                spins = dialog.findChildren(QAbstractSpinBox)  # shown or not: none is a sidebar field
                assert spins, name
                for spin in spins:
                    assert not isinstance(spin, PanelSpinBox), name
                    assert all(rect.width() >= 18 for rect in _spin_buttons(spin)), (name, _spin_buttons(spin))
        finally:
            for dialog in dialogs.values():
                dialog.close()
                dialog.deleteLater()
            app.processEvents()


def test_wheel_scrolls_the_sidebar() -> None:
    """RF-11: the wheel over a field without the focus scrolls the sidebar and leaves the value."""

    with _window(size=(1366, 600)) as (w, app):
        _choose(w._criterion_combo, "generalized_hoek_brown")
        app.processEvents()
        scroll = _sidebar(w)
        bar = scroll.verticalScrollBar()
        assert bar.maximum() > 0, "the sidebar must be taller than its view for this test"
        spin = w._widgets["sigci"]
        w._name_edit.setFocus()
        app.processEvents()
        before, position = spin.value(), bar.value()
        event = _wheel(spin, -1)
        app.processEvents()
        assert spin.value() == before
        assert not event.isAccepted()  # so Qt hands it to the parents, up to the scroll area
        _wheel(scroll.viewport(), -1)
        app.processEvents()
        assert bar.value() > position, (position, bar.value())
        # with the focus the wheel changes the value, as before
        spin.setFocus()
        app.processEvents()
        _wheel(spin, 1)
        assert spin.value() != before


# ------------------------------------------------------------- T7: a row that wraps whole


def test_wrap_row() -> None:
    """RF-13, RF-15: in one row when the items fit at their preferred width, else all in a column."""

    from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget

    from ogr_data.gui.forms import WrapRow

    app = _app()
    outer = QWidget()
    outer_layout = QVBoxLayout(outer)
    outer_layout.setContentsMargins(0, 0, 0, 0)
    host = QWidget()
    row = WrapRow(host)
    buttons = [QPushButton(text) for text in ("Soil classifier (USCS)…", "Fit lab data…", "s")]
    for button in buttons:
        row.addWidget(button)
    outer_layout.addWidget(host)
    outer_layout.addStretch(1)
    outer.show()
    try:
        spacing = row.spacing()
        preferred = sum(b.sizeHint().width() for b in buttons) + spacing * (len(buttons) - 1)
        assert host.sizeHint().width() == preferred
        # the minimum is the widest item: the row never widens the sidebar's minimum (spec 029 RF-5)
        assert host.minimumSizeHint().width() == max(b.minimumSizeHint().width() for b in buttons)

        def laid_out(width: int):
            outer.resize(width, 400)
            for _ in range(3):
                app.processEvents()
            return [b.geometry() for b in buttons]

        rects = laid_out(preferred)
        assert len({r.top() for r in rects}) == 1, rects  # one row
        assert all(a.right() < b.left() for a, b in zip(rects, rects[1:])), rects
        assert host.height() == max(b.sizeHint().height() for b in buttons)
        rects = laid_out(preferred - 1)
        assert len({r.left() for r in rects}) == 1, rects  # one column
        assert all(a.bottom() < b.top() for a, b in zip(rects, rects[1:])), rects
        assert host.height() >= sum(b.sizeHint().height() for b in buttons)
        for button, rect in zip(buttons, rects):
            assert rect.width() >= button.minimumSizeHint().width(), button.text()  # nothing cut
        # wider than needed: the row spreads over the width, nothing beyond it
        rects = laid_out(preferred + 90)
        assert len({r.top() for r in rects}) == 1 and rects[-1].right() <= host.width()
    finally:
        outer.close()
        outer.deleteLater()
        app.processEvents()


# ------------------------------------------------------------- T8: the collapsible section


def _section(title: str = "Materials", long_summary: bool = False):
    from PySide6.QtWidgets import QFormLayout, QLineEdit, QWidget

    from ogr_data.gui.collapsible import CollapsibleSection

    body = QWidget()
    form = QFormLayout(body)
    edit = QLineEdit("a field as wide as a sidebar row")
    form.addRow("Name", edit)
    section = CollapsibleSection("materials", title)
    section.set_body(body)
    section.set_summary("A very long material name that would widen the sidebar · 3 materials" * (3 if long_summary else 1))
    return section, edit


def test_section_toggles() -> None:
    """RF-2: a click on the header, Space or Enter with the focus on it fold and unfold the section."""

    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    app = _app()
    section, _edit = _section()
    host = _host(section)
    try:
        seen = []
        section.toggled.connect(seen.append)
        assert section.is_expanded() and section.body().isVisibleTo(section)
        QTest.mouseClick(section.toggle, Qt.MouseButton.LeftButton)
        assert not section.is_expanded() and not section.body().isVisibleTo(section)
        # a click anywhere on the header row (the summary) too
        QTest.mouseClick(section.summary_label, Qt.MouseButton.LeftButton)
        assert section.is_expanded()
        section.toggle.setFocus()
        app.processEvents()
        QTest.keyClick(section.toggle, Qt.Key.Key_Space)
        assert not section.is_expanded()
        QTest.keyClick(section.toggle, Qt.Key.Key_Return)
        assert section.is_expanded()
        QTest.keyClick(section.toggle, Qt.Key.Key_Enter)
        assert not section.is_expanded()
        assert seen == [False, True, False, True, False]
        section.set_expanded(True)
        assert section.is_expanded() and seen[-1] is True
        assert section.toggle.focusPolicy() == Qt.FocusPolicy.StrongFocus
    finally:
        host.close()
        host.deleteLater()
        app.processEvents()


def test_section_accessible_name() -> None:
    """U13: the header's accessible name carries the state, in English and in Spanish."""

    from ogr_data.gui import i18n

    app = _app()
    old = i18n.current_language()
    try:
        for language, title, folded, unfolded in (("en", "Materials", "collapsed", "expanded"),
                                                  ("es", "Materiales", "plegada", "desplegada")):
            i18n.set_language(language)
            section, _edit = _section(title)
            assert section.toggle.accessibleName() == f"{title}, {unfolded}", section.toggle.accessibleName()
            section.set_expanded(False)
            assert section.toggle.accessibleName() == f"{title}, {folded}", section.toggle.accessibleName()
            assert "3 materials" in section.toggle.accessibleDescription()
            section.deleteLater()
        app.processEvents()
    finally:
        i18n.set_language(old)


def test_section_summary_only_collapsed() -> None:
    """RF-3: the summary shows while folded, cut with "…", and a long one does not widen the section."""

    app = _app()
    short, _ = _section()
    long, _ = _section(long_summary=True)
    host = _host(short, long)
    try:
        assert not short.summary_label.isVisibleTo(short)
        short.set_expanded(False)
        long.set_expanded(False)
        app.processEvents()
        assert short.summary_label.isVisibleTo(short)
        assert short.summary() == long.summary()[: len(short.summary())]
        assert long.minimumSizeHint().width() == short.minimumSizeHint().width()
        assert long.sizeHint().width() == short.sizeHint().width()
        # the whole text in the header's tooltip
        assert long.summary() in long.toggle.toolTip()
        assert long.summary_label.text().endswith("…")
        short.set_expanded(True)
        app.processEvents()
        assert not short.summary_label.isVisibleTo(short)
    finally:
        host.close()
        host.deleteLater()
        app.processEvents()


def test_section_width_does_not_jump() -> None:
    """Spec 029 RF-5: folded or not, the section asks for the same widths; folded it is as tall as its header."""

    app = _app()
    section, edit = _section()
    host = _host(section)
    try:
        wide = (section.minimumSizeHint().width(), section.sizeHint().width())
        tall = section.sizeHint().height()
        edit.setFocus()
        app.processEvents()
        section.set_expanded(False)
        app.processEvents()
        assert (section.minimumSizeHint().width(), section.sizeHint().width()) == wide, (wide, section.minimumSizeHint(), section.sizeHint())
        assert section.sizeHint().height() < tall - edit.height()
        # the focus was inside: it goes to the header, not lost in a hidden field
        assert section.toggle.hasFocus()
    finally:
        host.close()
        host.deleteLater()
        app.processEvents()


def test_section_icons_by_theme() -> None:
    """RF-1, U13: a triangle that points right folded and down unfolded, readable on both themes."""

    from PySide6.QtCore import QSize

    app = _app()
    section, _ = _section()
    try:
        for theme, dark_mark in (("light", True), ("dark", False)):
            section.apply_theme(theme)
            images = {}
            for expanded in (True, False):
                section.set_expanded(expanded)
                image = section.toggle.icon().pixmap(QSize(12, 12)).toImage()
                marks = [image.pixelColor(x, y) for x in range(image.width()) for y in range(image.height())
                         if image.pixelColor(x, y).alpha() > 200]
                assert marks, (theme, expanded)
                lightness = sum(c.lightness() for c in marks) / len(marks)
                assert (lightness < 90) if dark_mark else (lightness > 190), (theme, expanded, lightness)
                # where the mark is: wider than tall pointing down, taller than wide pointing right
                xs = [x for x in range(image.width()) for y in range(image.height()) if image.pixelColor(x, y).alpha() > 200]
                ys = [y for x in range(image.width()) for y in range(image.height()) if image.pixelColor(x, y).alpha() > 200]
                images[expanded] = (max(xs) - min(xs), max(ys) - min(ys))
            assert images[True][0] > images[True][1] and images[False][1] > images[False][0], (theme, images)
    finally:
        section.deleteLater()
        app.processEvents()


# ------------------------------------------------------------- T9: errors in a folded section


def test_section_error_notice() -> None:
    """RF-6: a folded section with marked fields says how many, with an icon, and stays folded."""

    from PySide6.QtWidgets import QLabel

    from ogr_data.gui import i18n

    app = _app()
    section, _ = _section()
    notes = [QLabel(), QLabel()]
    for note in notes:
        section.body().layout().addRow(note)
        note.setVisible(False)
    section.register_notes(notes)
    host = _host(section)
    try:
        section.set_expanded(False)
        app.processEvents()
        assert not section.notice_label.isVisibleTo(section) and not section.notice_icon.isVisibleTo(section)
        notes[0].setText("GSI must be between 1 and 100.")
        notes[0].setVisible(True)
        app.processEvents()
        assert section.notice_label.isVisibleTo(section) and section.notice_icon.isVisibleTo(section)
        assert section.notice_label.text() == "1 value to correct"
        assert not section.notice_icon.pixmap().isNull()
        assert not section.is_expanded()  # it does not unfold by itself
        notes[1].setText("mi must be positive.")
        notes[1].setVisible(True)
        app.processEvents()
        assert section.notice_label.text() == "2 values to correct"
        assert "2 values to correct" in section.toggle.toolTip()
        # unfolded the notes themselves are in view: no notice
        section.set_expanded(True)
        app.processEvents()
        assert not section.notice_label.isVisibleTo(section)
        section.set_expanded(False)
        for note in notes:
            note.setVisible(False)
        app.processEvents()
        assert not section.notice_label.isVisibleTo(section)
        # in Spanish
        i18n.set_language("es")
        try:
            notes[0].setVisible(True)
            app.processEvents()
            assert section.notice_label.text() == "1 valor que corregir"
            notes[1].setVisible(True)
            app.processEvents()
            assert section.notice_label.text() == "2 valores que corregir"
        finally:
            i18n.set_language("en")
    finally:
        host.close()
        host.deleteLater()
        app.processEvents()

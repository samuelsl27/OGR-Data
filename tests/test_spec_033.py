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


# ------------------------------------------------------------- T10: the window's sections


def _sections(w):
    from ogr_data.gui.collapsible import CollapsibleSection

    inner = _sidebar(w).widget()
    return [s for s in inner.findChildren(CollapsibleSection) if s.parentWidget() is inner]


def test_sidebar_sections_in_order() -> None:
    """RF-1: five folding sections, each header with its title, in reading order."""

    from PySide6.QtCore import QPoint

    with _window() as (w, app):
        sections = _sections(w)
        assert [s.title() for s in sections] == [
            "Materials", "Material", "Stress range", "Parameters", "Stiffness (Linear Isotropic)"]
        assert [s.key for s in sections] == ["materials", "material", "stress_range", "parameters", "stiffness"]
        inner = _sidebar(w).widget()
        ys = [s.mapTo(inner, QPoint(0, 0)).y() for s in sections]
        assert ys == sorted(ys)
        assert all(s.is_expanded() for s in sections)
        _choose(w._criterion_combo, "cam_clay")
        app.processEvents()
        assert sections[-1].title() == "Stiffness (CamClay Isotropic)"
        assert sections[-1].toggle.text() == "Stiffness (CamClay Isotropic)"
    with _window("es") as (w, app):
        assert [s.title() for s in _sections(w)][:4] == ["Materiales", "Material", "Rango de tensiones", "Parámetros"]


def test_collapse_all_leaves_headers() -> None:
    """Edge case: everything folded shows only the headers, and nothing to scroll."""

    from PySide6.QtWidgets import QAbstractSpinBox, QComboBox, QLineEdit, QTreeWidget

    with _collapsed_setting(None), _window() as (w, app):
        _choose(w._criterion_combo, "generalized_hoek_brown")
        app.processEvents()
        sections = _sections(w)
        for section in sections:
            section.set_expanded(False)
        for _ in range(3):
            app.processEvents()
        scroll = _sidebar(w)
        inner = scroll.widget()
        assert not scroll.verticalScrollBar().isVisible()
        for cls in (QAbstractSpinBox, QComboBox, QLineEdit, QTreeWidget):
            shown = [x for x in inner.findChildren(cls) if x.isVisibleTo(inner) and not isinstance(x.parent(), QAbstractSpinBox)]
            assert not shown, (cls.__name__, shown)
        assert all(s.toggle.isVisibleTo(inner) for s in sections)
        bottom = max(s.geometry().bottom() for s in sections)
        assert bottom < 5 * 60, bottom  # headers only


# ------------------------------------------------------------- T11: the folded state is remembered


@contextmanager
def _collapsed_setting(value=None):
    """The program setting of the folded sections, set to ``value`` (None: absent) and restored after (rule 5)."""

    from ogr_data.gui.settings import app_settings

    settings = app_settings()
    had, old = settings.contains("sidebar_collapsed"), settings.value("sidebar_collapsed")
    if value is None:
        settings.remove("sidebar_collapsed")
    else:
        settings.setValue("sidebar_collapsed", value)
    try:
        yield settings
    finally:
        if had:
            settings.setValue("sidebar_collapsed", old)
        else:
            settings.remove("sidebar_collapsed")


def test_first_time_all_expanded() -> None:
    """RF-4, RF-17: with nothing saved every section is unfolded (the Residual block, RF-17, is folded)."""

    with _collapsed_setting(None):
        with _window() as (w, app):
            assert all(s.is_expanded() for s in _sections(w))
            assert w.collapsed_sections() == {"residual"}


def test_collapsed_state_is_remembered() -> None:
    """RF-4: what is folded is a program setting, read by the next window and kept across a language switch."""

    with _collapsed_setting(None) as settings:
        with _window() as (w, app):
            sections = {s.key: s for s in _sections(w)}
            sections["materials"].set_expanded(False)
            sections["stiffness"].set_expanded(False)
            app.processEvents()
            saved = set(str(settings.value("sidebar_collapsed")).split(","))
            assert saved == {"materials", "stiffness", "residual"}, saved
            # a language switch opens a new window: it keeps the state
            spanish = w.set_language("es")
            try:
                app.processEvents()
                folded = {s.key for s in _sections(spanish) if not s.is_expanded()}
                assert folded == {"materials", "stiffness"}, folded
            finally:
                spanish.set_language("en").close()
                app.processEvents()
        with _window() as (w, app):
            folded = {s.key for s in _sections(w) if not s.is_expanded()}
            assert folded == {"materials", "stiffness"}, folded
        # nothing folded is saved too (an empty list, not the default)
        settings.setValue("sidebar_collapsed", "")
        with _window() as (w, app):
            assert w.collapsed_sections() == set()


def test_collapse_is_not_an_edit() -> None:
    """RF-7: folding adds no undo step and does not mark the project as changed."""

    with _collapsed_setting(None):
        with _window() as (w, app):
            texts, state = w._history.texts(), w._state()
            modified = (w._history.modified, w.isWindowModified())
            for section in _sections(w):
                section.set_expanded(False)
                section.set_expanded(True)
                section.set_expanded(False)
            app.processEvents()
            w._checkpoint()  # as any later edit would: folding left nothing to record
            assert w._history.texts() == texts
            assert w._state() == state
            assert (w._history.modified, w.isWindowModified()) == modified


# ------------------------------------------------------------- T12: the menu


def _sections_menu(w):
    from ogr_data.gui.accelerators import plain

    view = next(a.menu() for a in w.menuBar().actions() if plain(a.text()) in ("View", "Vista"))  # "Vista" in the program (spec 024), «Ver» in the spec
    return next(a.menu() for a in view.actions() if a.menu() is not None and plain(a.text()) in
                ("Panel sections", "Secciones del panel"))


def test_panel_sections_menu() -> None:
    """RF-5: View > Panel sections, one checkable entry per section (and the Residual block), all / none."""

    from ogr_data.gui.accelerators import plain

    with _collapsed_setting(None):
        with _window() as (w, app):
            menu = _sections_menu(w)
            entries = [a for a in menu.actions() if not a.isSeparator()]
            assert [plain(a.text()) for a in entries] == [
                "Materials", "Material", "Stress range", "Parameters", "Residual", "Stiffness",
                "Expand All", "Collapse All"]
            checkable = entries[:6]
            assert all(a.isCheckable() for a in checkable)
            assert [a.isChecked() for a in checkable] == [True, True, True, True, False, True]
            sections = {s.key: s for s in _sections(w)}
            # the entry moves the header, and the header the entry
            checkable[0].trigger()
            assert not sections["materials"].is_expanded()
            sections["materials"].set_expanded(True)
            assert checkable[0].isChecked()
            entries[7].trigger()  # Collapse All
            assert not any(s.is_expanded() for s in sections.values())
            assert not any(a.isChecked() for a in checkable)
            assert w.collapsed_sections() == {"materials", "material", "stress_range", "parameters", "residual",
                                              "stiffness"}
            entries[6].trigger()  # Expand All
            assert all(s.is_expanded() for s in sections.values()) and all(a.isChecked() for a in checkable)
            # a criterion without residual parameters: the entry says why it does nothing
            _choose(w._criterion_combo, "norsand")
            app.processEvents()
            assert not checkable[4].isEnabled() and checkable[4].toolTip()
            _choose(w._criterion_combo, "mohr_coulomb")
            app.processEvents()
            assert checkable[4].isEnabled()
    with _window("es") as (w, app):
        texts = [plain(a.text()) for a in _sections_menu(w).actions() if not a.isSeparator()]
        assert texts[-2:] == ["Desplegar todo", "Plegar todo"] and texts[0] == "Materiales"


# ------------------------------------------------------------- T13: the pick buttons


def test_pick_buttons_are_icons() -> None:
    """RF-12, U11, U12: a square icon button beside its field, >= 24 px, saying which table it opens."""

    from PySide6.QtCore import QPoint, QSize
    from PySide6.QtWidgets import QToolButton

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA

    with_tables = [key for key, crit in CRITERIA.items() if any(f.pick for f in crit.fields)]
    for language, verb in (("en", "Pick {0} from a table…"), ("es", "Elegir {0} de una tabla…")):
        with _window(language) as (w, app):
            for criterion in with_tables:
                _choose(w._criterion_combo, criterion)
                for _ in range(3):
                    app.processEvents()
                picks = [f.key for f in CRITERIA[criterion].fields if f.pick]
                assert set(w._pick_buttons) == set(picks), criterion
                for key, button in w._pick_buttons.items():
                    tag = f"{language}/{criterion}/{key}"
                    field = w._widgets[key]
                    assert isinstance(button, QToolButton) and not button.text(), tag
                    assert button.width() >= 24 and button.height() >= 24 and button.width() == button.height(), tag
                    # on the line of its field
                    centre = lambda x: x.mapTo(w, QPoint(0, x.height() // 2)).y()  # noqa: E731
                    assert abs(centre(button) - centre(field)) <= 2, tag
                    name = verb.format(pb.symbol(criterion, key))
                    assert button.accessibleName() == name, (tag, button.accessibleName())
                    assert button.toolTip().startswith(name) and "(" in button.toolTip(), tag
            # the icon in both themes: a mark that reads on the button
            _choose(w._criterion_combo, "generalized_hoek_brown")
            app.processEvents()
            for theme, dark_mark in (("light", True), ("dark", False)):
                w._set_theme(theme)
                app.processEvents()
                image = w._pick_buttons["sigci"].icon().pixmap(QSize(16, 16)).toImage()
                marks = [image.pixelColor(x, y) for x in range(image.width()) for y in range(image.height())
                         if image.pixelColor(x, y).alpha() > 200]
                assert len(marks) > 20, theme
                lightness = sum(c.lightness() for c in marks) / len(marks)
                assert (lightness < 90) if dark_mark else (lightness > 190), (theme, lightness)


# ------------------------------------------------------------- T14: the material's two buttons


def _set_width(w, width: int) -> None:
    splitter = w.centralWidget()
    total = sum(splitter.sizes())
    splitter.setSizes([width, total - width])
    for _ in range(3):
        _app().processEvents()


def test_material_buttons_row() -> None:
    """RF-13: the classifier and the fit side by side when both fit whole, else one below the other, never cut.

    The widths depend on the fonts (offscreen without a font folder they are
    wider than Windows'): the row is checked where it fits and the column at
    the sidebar's minimum, where in these fonts it does not.
    """

    for language in ("en", "es"):
        with _window(language, size=(2600, 900)) as (w, app):  # room for the graphs whatever the fonts measure
            a, b = w._classifier_button, w._fit_button
            host = a.parentWidget()
            _set_width(w, _sidebar(w).sizeHint().width() + 40)
            assert host.width() >= host.sizeHint().width(), language
            assert a.geometry().top() == b.geometry().top(), language  # one row
            assert a.geometry().right() < b.geometry().left()
            _set_width(w, 50)  # the splitter stops at the sidebar's minimum (spec 029 RF-5)
            if host.width() < host.sizeHint().width():
                assert a.geometry().left() == b.geometry().left() and a.geometry().bottom() < b.geometry().top(), language
            for button in (a, b):
                assert button.width() >= button.minimumSizeHint().width(), (language, button.text())
                assert button.width() >= button.fontMetrics().horizontalAdvance(button.text()), (language, button.text())


# ------------------------------------------------------------- T15, T16: the blocks of parameters


def _block_layout(w):
    """(title, container) of each block shown under Parameters, in order."""

    from PySide6.QtWidgets import QLabel

    from ogr_data.gui.collapsible import CollapsibleSection

    out = []
    for container in w._block_widgets:
        if isinstance(container, CollapsibleSection):
            out.append((container.title(), container))
        else:
            titles = [x for x in container.findChildren(QLabel) if x.objectName() == "blockTitle"]
            out.append((titles[0].text() if titles else "", container))
    return out


def test_ghb_blocks() -> None:
    """RF-14 (as changed on 2026-11-29): five blocks, each field in its own."""

    from ogr_data.core import parameter_blocks as pb

    with _collapsed_setting(None):
        with _window() as (w, app):
            _choose(w._criterion_combo, "generalized_hoek_brown")
            app.processEvents()
            layout = _block_layout(w)
            assert [title for title, _ in layout] == [
                "Classification", "Criterion constants", "Deformability", "Tensile", "Residual"]
            for (title, container), block in zip(layout, pb.blocks("generalized_hoek_brown")):
                for key in block.fields:
                    assert container.isAncestorOf(w._widgets[key]), (title, key)
            # the blocks are in reading order inside Parameters
            ys = [c.geometry().top() for _, c in layout]
            assert ys == sorted(ys)
    with _window("es") as (w, app):
        _choose(w._criterion_combo, "generalized_hoek_brown")
        app.processEvents()
        assert [title for title, _ in _block_layout(w)] == [
            "Clasificación", "Constantes del criterio", "Deformabilidad", "Tracción", "Residual"]


def test_mb_s_a_in_one_row() -> None:
    """RF-15: mb, s and a in one row of three fields when they fit, else one below the other; labels with buddies."""

    from PySide6.QtWidgets import QLabel

    with _window(size=(2600, 900)) as (w, app):
        _choose(w._criterion_combo, "generalized_hoek_brown")
        app.processEvents()
        spins = [w._widgets[k] for k in ("mb", "s", "a")]
        host = spins[0].parentWidget().parentWidget()  # pair -> the row
        assert all(host.isAncestorOf(s) for s in spins)
        _set_width(w, _sidebar(w).sizeHint().width() + 40)
        assert host.width() >= host.sizeHint().width()
        ys = {s.mapTo(host, s.rect().topLeft()).y() for s in spins}
        assert len(ys) == 1, ys  # one row
        _set_width(w, 50)
        if host.width() < host.sizeHint().width():
            ys = [s.mapTo(host, s.rect().topLeft()).y() for s in spins]
            assert ys == sorted(ys) and len(set(ys)) == 3, ys
        for spin in spins:
            assert spin.width() >= spin.minimumSizeHint().width() - 1
        inner = _sidebar(w).widget()
        for key, spin in zip(("mb", "s", "a"), spins):
            label = next(lab for lab in inner.findChildren(QLabel) if lab.buddy() is spin)
            assert label.text() == key
        # GSI mode: they show the values computed from GSI, mi and D, not editable (spec 028)
        assert not any(s.isEnabled() for s in spins)
        assert spins[0].value() > 0 and 0 < spins[1].value() < 1 and 0.5 <= spins[2].value() < 0.7
        # their range notes sit under the row
        note = w._field_notes["mb"]
        assert host.parentWidget().isAncestorOf(note) or note.parentWidget() is host.parentWidget()


def test_blocks_for_every_criterion() -> None:
    """RF-16: the core's blocks for every criterion, no field lost, none over nine, table fields in theirs."""

    from ogr_data.core import parameter_blocks as pb
    from ogr_data.core.models import CRITERIA

    with _window() as (w, app):
        for criterion, crit in CRITERIA.items():
            _choose(w._criterion_combo, criterion)
            app.processEvents()
            layout = _block_layout(w)
            blocks = pb.blocks(criterion)
            assert [title for title, _ in layout] == [b.title for b in blocks], criterion
            for (title, container), block in zip(layout, blocks):
                assert len(block.fields) <= 9
                for key in block.fields:
                    assert container.isAncestorOf(w._widgets[key]), (criterion, title, key)
            assert set(w._widgets) == {f.key for f in crit.fields}, criterion
        # spec 013b: the hardening tables are in the Cone and Cap blocks
        _choose(w._criterion_combo, "softening_hardening")
        app.processEvents()
        titles = dict(_block_layout(w))
        assert titles["Cone"].isAncestorOf(w._widgets["cone_hardening_table"])
        assert titles["Cap"].isAncestorOf(w._widgets["cap_hardening_table"])


def test_residual_block_collapsible() -> None:
    """RF-17: the Residual block folds, folded the first time; header and menu entry are one state."""

    from ogr_data.gui.collapsible import CollapsibleSection

    with _collapsed_setting(None) as settings:
        with _window() as (w, app):
            _choose(w._criterion_combo, "mohr_coulomb")
            app.processEvents()
            residual = w._residual_section
            assert isinstance(residual, CollapsibleSection) and not residual.is_expanded()
            assert not w._widgets["residual_cohesion"].isVisibleTo(_sidebar(w).widget())
            entry = w._section_actions["residual"]
            assert not entry.isChecked()
            residual.toggle.click()
            assert residual.is_expanded() and entry.isChecked()
            assert w._widgets["residual_cohesion"].isVisibleTo(_sidebar(w).widget())
            assert "residual" not in str(settings.value("sidebar_collapsed"))
            # another criterion with a residual block keeps the choice
            _choose(w._criterion_combo, "generalized_hoek_brown")
            app.processEvents()
            assert w._residual_section is not residual and w._residual_section.is_expanded()
            entry.trigger()
            assert not w._residual_section.is_expanded()
            # a criterion without one: no residual section
            _choose(w._criterion_combo, "norsand")
            app.processEvents()
            assert w._residual_section is None


# ------------------------------------------------------------- T17: the summaries


def test_section_summaries() -> None:
    """RF-3, RF-17: the six summaries, in kPa and in MPa, in English and in Spanish."""

    for language in ("en", "es"):
        with _collapsed_setting(None):
            with _window(language) as (w, app):
                _choose(w._criterion_combo, "generalized_hoek_brown")
                w.set_form_values({"sigci": 75000.0, "gsi": 50.0, "mi": 10.0, "d": 0.0})
                app.processEvents()
                s = {sec.key: sec.summary() for sec in w._sidebar_sections()}
                name = w._current_material().name
                if language == "en":
                    assert s["materials"] == f"{name} · 1 material", s["materials"]
                    assert s["material"] == "Generalized Hoek Brown", s["material"]
                    assert s["parameters"] == "σci 75000 kPa · GSI 50 · mi 10 · D 0", s["parameters"]
                    assert s["stiffness"].startswith("E ") and " kPa · ν 0.3" in s["stiffness"], s["stiffness"]
                    assert s["residual"] == "same as peak", s["residual"]
                    assert s["stress_range"].startswith(w._application_combo.currentText() + " · σ₃max "), s["stress_range"]
                    w._set_stress_unit("MPa")
                    app.processEvents()
                    s = {sec.key: sec.summary() for sec in w._sidebar_sections()}
                    assert s["parameters"] == "σci 75 MPa · GSI 50 · mi 10 · D 0", s["parameters"]
                    assert s["stress_range"].endswith(" MPa") and " kPa" not in s["stiffness"], s
                    w._set_stress_unit("kPa")
                    # Define by mb, s, a: the values that count (RF-3 as changed on 2026-11-29)
                    _choose(w._widgets["define_by"], "mb, s, a")
                    app.processEvents()
                    assert w._sections["parameters"].summary().startswith("σci 75000 kPa · mb "), w._sections["parameters"].summary()
                    # the residual set: its values once it is no longer the peak's
                    w._widgets["set_residual_to_peak"].setChecked(False)
                    app.processEvents()
                    assert w._residual_section.summary().startswith("mb "), w._residual_section.summary()
                else:
                    assert s["materials"].endswith(" · 1 material")
                    assert s["material"] == "Hoek Brown generalizado", s["material"]
                    assert s["residual"] == "igual al pico"
                    w.set_form_values({"mi": 10.5})
                    app.processEvents()
                    assert "mi 10,5" in w._sections["parameters"].summary()
                    _choose(w._criterion_combo, "mohr_coulomb")
                    app.processEvents()
                    assert w._sections["parameters"].summary().startswith("c "), w._sections["parameters"].summary()
                    assert "φ" in w._sections["parameters"].summary()


def test_summaries_follow_material_and_criterion() -> None:
    """Edge case: with sections folded the summaries follow the material and the criterion; the state stays."""

    with _collapsed_setting(None):
        with _window() as (w, app):
            for section in w._sidebar_sections():
                section.set_expanded(False)
            w._add_material("rock")
            app.processEvents()
            name = w._current_material().name
            assert w._sections["materials"].summary() == f"{name} · 2 materials"
            _choose(w._criterion_combo, "mohr_coulomb")
            app.processEvents()
            assert w._sections["material"].summary() == "Mohr Coulomb"
            assert w._sections["parameters"].summary().startswith("c ")
            assert not any(s.is_expanded() for s in w._sidebar_sections())  # the Residual block of MC too
            w._tree.setCurrentItem(w._tree.topLevelItem(0))
            app.processEvents()
            assert w._sections["materials"].summary().startswith(w._project.materials[0].name + " · ")
            for section in w._sidebar_sections():
                section.set_expanded(True)


def test_summaries_follow_undo() -> None:
    """RF-3: a value changed by Undo is the one the summary says."""

    with _window() as (w, app):
        _choose(w._criterion_combo, "generalized_hoek_brown")
        app.processEvents()
        w._close_history_group()
        w.set_form_values({"gsi": 65.0})
        app.processEvents()
        w._close_history_group()
        assert "GSI 65" in w._sections["parameters"].summary()
        w.undo()
        app.processEvents()
        summary = w._sections["parameters"].summary()
        assert "GSI 65" not in summary and f"GSI {w._widgets['gsi'].value():g}" in summary, summary


# ------------------------------------------------------------- T18: errors in folded sections


def test_collapsed_section_shows_errors() -> None:
    """RF-6: a value to correct in a folded section is said in its header; none unfolds by itself."""

    with _collapsed_setting(None):
        with _window() as (w, app):
            _choose(w._criterion_combo, "generalized_hoek_brown")
            app.processEvents()
            params, rng = w._sections["parameters"], w._sections["stress_range"]
            params.set_expanded(False)
            w.set_form_values({"gsi": 0.0})
            app.processEvents()
            assert params.notice_label.isVisibleTo(params) and params.notice_label.text() == "1 value to correct"
            assert not params.is_expanded()
            w.set_form_values({"gsi": 50.0})
            app.processEvents()
            assert not params.notice_label.isVisibleTo(params)
            # a residual GSI out of range, with the Residual block folded and Parameters open
            params.set_expanded(True)
            w._widgets["set_residual_to_peak"].setChecked(False)
            w.set_form_values({"gsi_residual": 0.0})
            app.processEvents()
            residual = w._residual_section
            assert not residual.is_expanded()
            assert residual.notice_label.isVisibleTo(residual) and residual.notice_label.text() == "1 value to correct"
            w.set_form_values({"gsi_residual": 40.0})
            app.processEvents()
            assert not residual.notice_label.isVisibleTo(residual)
            # unit weight 0 with the stress range folded (spec 031 RF-16)
            _choose(w._application_combo, "tunnel")
            app.processEvents()
            rng.set_expanded(False)
            w._unit_weight.setValue(0.0)
            app.processEvents()
            assert rng.notice_label.isVisibleTo(rng), rng.toggle.toolTip()
            assert not rng.is_expanded()
            w._unit_weight.setValue(26.0)
            app.processEvents()
            assert not rng.notice_label.isVisibleTo(rng)
            rng.set_expanded(True)


# ------------------------------------------------------------- T19: Spanish and the space


def test_sidebar_in_spanish() -> None:
    """RNF of language, U14: headers, menu, summaries, notices and tooltips in Spanish."""

    from ogr_data.gui.accelerators import plain

    with _collapsed_setting(None):
        with _window("es") as (w, app):
            _choose(w._criterion_combo, "generalized_hoek_brown")
            app.processEvents()
            sections = w._sidebar_sections()
            assert [s.title() for s in sections] == [
                "Materiales", "Material", "Rango de tensiones", "Parámetros", "Residual", "Rigidez (Lineal isótropo)"]
            assert sections[0].toggle.accessibleName() == "Materiales, desplegada"
            sections[0].set_expanded(False)
            assert sections[0].toggle.accessibleName() == "Materiales, plegada"
            assert sections[0].summary().endswith("· 1 material")
            sections[0].set_expanded(True)
            texts = [plain(a.text()) for a in _sections_menu(w).actions() if not a.isSeparator()]
            assert texts == ["Materiales", "Material", "Rango de tensiones", "Parámetros", "Residual", "Rigidez",
                             "Desplegar todo", "Plegar todo"], texts
            assert all(a.statusTip().startswith(("Muestra", "Despliega", "Pliega")) for a in _sections_menu(w).actions()
                       if not a.isSeparator()), [a.statusTip() for a in _sections_menu(w).actions()]
            assert w._pick_buttons["sigci"].accessibleName() == "Elegir σci de una tabla…"
            params = w._sections["parameters"]
            params.set_expanded(False)
            w.set_form_values({"gsi": 0.0})
            app.processEvents()
            assert params.notice_label.text() == "1 valor que corregir"
            w.set_form_values({"gsi": 50.0})
            params.set_expanded(True)


_MEASURE = r'''
import json, sys, tempfile
sys.path.insert(0, sys.argv[1])
from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QApplication, QScrollArea
app = QApplication([])
from ogr_data.gui.settings import isolate_for_tests
isolate_for_tests(tempfile.mkdtemp())
from ogr_data.gui import i18n
from ogr_data.gui.main_window import MainWindow
out = []
for style in ("Fusion", "windows11"):
    if style.lower() not in [k.lower() for k in __import__("PySide6.QtWidgets", fromlist=["QStyleFactory"]).QStyleFactory.keys()]:
        continue
    app.setStyle(style)
    for language in ("en", "es"):
        i18n.set_language(language)
        w = MainWindow()
        w.ask_unsaved = lambda: "discard"
        w.resize(1366, 728)
        w.show()
        w._criterion_combo.setCurrentIndex(w._criterion_combo.findData("generalized_hoek_brown"))
        w._sections["materials"].set_expanded(False)
        for _ in range(6):
            app.processEvents()
        scroll = w.findChild(QScrollArea, "sidebar")
        inner = scroll.widget()
        row = w._widgets["mb"].parentWidget().parentWidget()
        out.append({"style": style, "language": language,
                    "top": w._sections["material"].mapTo(inner, QPoint(0, 0)).y(),
                    "bottom": row.mapTo(inner, QPoint(0, row.height())).y(),
                    "view": scroll.viewport().height(), "scrolled": scroll.verticalScrollBar().value()})
        w.close()
        w.deleteLater()
        app.processEvents()
print(json.dumps(out))
'''


def test_ghb_fits_without_scrolling() -> None:
    """RF-18, U1: at 1366x728 (maximized on a 1366x768 screen), GHB and Materials folded:
    from the Material section down to the row of mb, s and a, in view without scrolling.

    Measured in a process of its own with the Windows fonts: the suite's
    offscreen fonts (no font folder) are wider and taller than any a user
    sees, and the font folder can only be given before the application starts.
    """

    import json
    import os
    import subprocess
    import sys
    from pathlib import Path

    from tests._needs import windows_fonts

    fonts = windows_fonts()  # spec 043 RF-10: skipped where they are missing
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QPA_FONTDIR=fonts.as_posix())
    root = Path(__file__).resolve().parents[1]
    done = subprocess.run([sys.executable, "-c", _MEASURE, str(root)], env=env, capture_output=True, text=True,
                          timeout=300)
    assert done.returncode == 0 or done.stdout.strip(), done.stderr[-2000:]
    results = json.loads(done.stdout.strip().splitlines()[-1])
    assert {(r["style"], r["language"]) for r in results} >= {("Fusion", "en"), ("Fusion", "es")}, results
    for r in results:
        assert r["scrolled"] == 0 and r["top"] < 60, r
        assert r["bottom"] <= r["view"], r


# ------------------------------------------------------------- T20: nothing lost, nothing recomputed


def _menu_action(w, top: str, text: str):
    from ogr_data.gui.accelerators import plain

    menu = next(a.menu() for a in w.menuBar().actions() if plain(a.text()) == top)
    return next(a for a in menu.actions() if plain(a.text()) == text)


def test_nothing_lost() -> None:
    """RF-19: with every section folded the panel's functions are still reachable from the menus and work."""

    with _collapsed_setting(None):
        with _window() as (w, app):
            for section in w._sidebar_sections():
                section.set_expanded(False)
            for text in ("Add Material", "Add Rock Template", "Add Soil Template", "Duplicate Material",
                         "Rename Material", "Color…", "Automatic color", "Delete Material", "Material Database…",
                         "Soil classifier (USCS)…", "Fit lab data…", "Deduce Equivalent GSI"):
                assert _menu_action(w, "Materials", text) is not None, text
            _menu_action(w, "Materials", "Add Rock Template").trigger()
            app.processEvents()
            assert len(w._project.materials) == 2
            _menu_action(w, "Materials", "Duplicate Material").trigger()
            app.processEvents()
            assert len(w._project.materials) == 3
            _menu_action(w, "Materials", "Automatic color").trigger()
            _menu_action(w, "Materials", "Delete Material").trigger()
            app.processEvents()
            assert len(w._project.materials) == 2
            # Define by and the deduction of the equivalent GSI (spec 028)
            _choose(w._criterion_combo, "generalized_hoek_brown")
            app.processEvents()
            _choose(w._widgets["define_by"], "mb, s, a")
            app.processEvents()
            deduce = _menu_action(w, "Materials", "Deduce Equivalent GSI")
            assert deduce.isEnabled()
            deduce.trigger()
            app.processEvents()
            assert w._widgets["define_by"].currentData() == "GSI"
            # the pick buttons are still there and wired (they open their tables, modal: not opened here)
            assert set(w._pick_buttons) == {"sigci", "gsi", "mi", "d", "ei"}
            assert all(b.isEnabled() for b in w._pick_buttons.values())
            # the classifier and the fit: the same actions as the buttons, enabled
            assert _menu_action(w, "Materials", "Soil classifier (USCS)…").isEnabled()
            assert _menu_action(w, "Materials", "Fit lab data…").isEnabled()
            for section in w._sidebar_sections():
                section.set_expanded(True)


def test_same_results_collapsed() -> None:
    """RNF: folding changes no number: the same parameters and the same groups of results."""

    with _collapsed_setting(None):
        with _window() as (w, app):
            for criterion in ("generalized_hoek_brown", "mohr_coulomb", "power_curve"):
                _choose(w._criterion_combo, criterion)
                app.processEvents()
                params, groups, text = w._params(), w._results.groups(), w._results.results_text()
                for section in w._sidebar_sections():
                    section.set_expanded(False)
                app.processEvents()
                assert w._params() == params and w._results.groups() == groups, criterion
                assert w._results.results_text() == text
                for section in w._sidebar_sections():
                    section.set_expanded(True)


def test_collapse_is_fast() -> None:
    """RNF: folding or unfolding takes less than 100 ms and redraws no graph."""

    import time

    with _collapsed_setting(None):
        with _window() as (w, app):
            _choose(w._criterion_combo, "generalized_hoek_brown")
            for _ in range(10):  # the drawing the change of criterion queued is not the fold's
                app.processEvents()
            calls = []
            for canvas in (w._principal, w._shear):
                original = canvas.redraw
                canvas.redraw = lambda *a, _o=original, **k: (calls.append(1), _o(*a, **k))[1]
            slowest = (0.0, "")
            try:
                for section in w._sidebar_sections():
                    for expanded in (False, True):
                        start = time.perf_counter()
                        section.set_expanded(expanded)
                        app.processEvents()
                        elapsed = time.perf_counter() - start
                        slowest = max(slowest, (elapsed, f"{section.key} {'unfold' if expanded else 'fold'}"))
                assert not calls, len(calls)
            finally:
                for canvas in (w._principal, w._shear):
                    del canvas.redraw
    from tests._needs import timing

    timing(slowest[0], 0.1, f"slowest fold: {slowest[1]}")  # spec 043 RF-11: skipped on CI

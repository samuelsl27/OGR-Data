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


def _wheel(widget, steps: int = -1) -> None:
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent

    centre = QPointF(widget.rect().center())
    event = QWheelEvent(centre, QPointF(widget.mapToGlobal(QPoint(int(centre.x()), int(centre.y())))), QPoint(0, 0),
                        QPoint(0, 120 * steps), Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                        Qt.ScrollPhase.NoScrollPhase, False)
    _app().sendEvent(widget, event)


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
